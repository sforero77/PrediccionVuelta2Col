#!/usr/bin/env python3
"""
FASE 7 · Artefactos de datos para la web narrativa
==================================================
Genera, para el scrollytelling: (1) puntos de votación (puestos con coords + censo),
(2) matrices de transferencia (nacional + clusters izq/der) como JSON, (3) pronóstico
por municipio con BANDA de confianza (lo/hi) para popups con Arcade.

OJO BLAS → einsum (vía módulos). PROJ fix embebido.
Uso: python -m src.despliegue.web_data
"""
from __future__ import annotations
import os, sys, json, argparse
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # consola Windows cp1252 → no tumba prints unicode
except Exception:
    pass
_proj = os.path.join(sys.prefix, "Library", "share", "proj")
if os.path.isfile(os.path.join(_proj, "proj.db")):
    os.environ["PROJ_DATA"] = _proj; os.environ["PROJ_LIB"] = _proj
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from src.transporte.transporte_relativo import ROWS, COLS, TODOS, VIEJOS, matriz_rel

WEB = Path("web/public/data"); GEO = Path("data/interim/geografico")
# Fallback de semi-ancho para un municipio SIN Monte Carlo (hoy no ocurre: el merge cubre las
# 1.121 features). Ligado a la mediana del semi-ancho MC (~8pp), NO al semi-ancho nacional: por
# diseño la banda municipal (solo composición) es MÁS ESTRECHA que la nacional t(3) [29,72]. (E5)
BANDA = 8.0


def _alinea(m):
    T = pd.DataFrame(0.0, index=ROWS, columns=COLS)
    for r in m.index:
        for c in m.columns:
            if r in ROWS and c in COLS: T.loc[r, c] = m.loc[r, c]
    return T.div(T.sum(axis=1).replace(0, 1), axis=0)


def matriz_media(patron):
    Ms = []
    for a in TODOS:
        f = GEO / str(a) / patron
        if f.exists(): Ms.append(_alinea(pd.read_csv(f, index_col=0)))
    M = sum(Ms) / len(Ms)
    # reducir a filas relevantes × {FIN_R,FIN_L} renormalizado sobre los 2 finalistas
    filas = ["FIN_R", "FIN_L", "ELIM_R", "ELIM_C", "OTHERS"]
    sub = M.loc[filas, ["FIN_R", "FIN_L"]]
    sub = sub.div(sub.sum(axis=1).replace(0, 1), axis=0)
    return (sub * 100).round(0).astype(int).values.tolist()


def matriz_prediccion_nacional():
    """La matriz que el visor MUESTRA en el paso 'El método' = la MISMA que produce el pronóstico:
    promedio ponderado (2010/2014 a 0.5) de las matrices de transferencia EI de los 4 balotajes,
    reducida a 'a dónde va cada bloque de 1ª vuelta' entre los dos finalistas. Antes se mostraba una
    versión de `data/interim/geografico` que difería 1-6pp de la usada (incoherencia de honestidad)."""
    pesos = {a: 0.5 if a in VIEJOS else 1.0 for a in TODOS}; tot = sum(pesos.values())
    Mbar = sum((pesos[a] / tot) * matriz_rel(a) for a in TODOS)
    filas = ["FIN_R", "FIN_L", "ELIM_R", "ELIM_C", "OTHERS"]
    sub = Mbar.loc[filas, ["FIN_R", "FIN_L"]]
    sub = sub.div(sub.sum(axis=1).replace(0, 1), axis=0)
    return (sub * 100).round(0).astype(int).values.tolist()


TRANS = Path("data/interim/transporte")

# Fuente remota (Cloudflare R2): permite regenerar el visor SIN el árbol de datos local.
# R2 bloquea el User-Agent por defecto de urllib → hay que mandar uno de navegador.
import urllib.request
R2_BASE = "https://pub-8ae944c7d4b944a0a5c3e5ef2ecae877.r2.dev/predicciones"
CACHE = Path("data/_remoto")


# Override local (--local): usar los artefactos recién regenerados en disco en vez de bajar de R2,
# para un ciclo de regeneración completo offline (AR8). Sin --local, R2 es la única fuente (portable).
USAR_LOCAL = False
LOCAL_FUENTES = {
    "pronostico_2026_cv.parquet": Path("data/interim/transporte/pronostico_2026_cv.parquet"),
    "montecarlo_muni_2026.parquet": Path("data/interim/transporte/montecarlo_muni_2026.parquet"),
    "pronostico_2026.parquet": Path("salida/despliegue/pronostico_2026.parquet"),
    "puestos_2026.parquet": Path("data/interim/2026/puestos_2026.parquet"),
}


def fuente(nombre):
    """Ruta de un insumo. Con --local usa el artefacto regenerado en disco si existe; si no, lo baja
    desde R2 (única fuente portable). R2 bloquea el User-Agent de urllib → uno de navegador."""
    if USAR_LOCAL:
        loc = LOCAL_FUENTES.get(nombre)
        if loc and loc.exists():
            print(f"  · local: {loc}")
            return str(loc)
    CACHE.mkdir(parents=True, exist_ok=True)
    dst = CACHE / nombre
    req = urllib.request.Request(f"{R2_BASE}/{nombre}", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dst, "wb") as f:
        f.write(r.read())
    print(f"  ↓ R2: {nombre}")
    return str(dst)


def banda_municipal(g):
    """pred_lo/pred_hi por municipio = banda de COMPOSICIÓN del Monte Carlo, anclada al punto
    desplegado (garantiza lo ≤ punto ≤ hi). Refleja la incertidumbre de TRANSFERENCIA en este
    municipio (matriz histórica + endoso Paloma + turnout): más voto en bloques que se reparten
    (eliminados de derecha, Fajardo, Others) → banda más ancha. Anchos asimétricos del MC.

    NO incluye el error OOS/analogía nacional (esa es la banda más amplia del veredicto). Por
    diseño, las bandas municipales son más estrechas que la banda nacional [37,63].
    """
    mc = pd.read_parquet(fuente("montecarlo_muni_2026.parquet"))
    mc["cod_mpio"] = mc["cod_mpio"].astype(str)
    g["cod_mpio"] = g["cod_mpio"].astype(str)
    mc["lo_w"] = (mc["mc_med"] - mc["mc_lo"]).clip(lower=0)    # ½-ancho inferior (MC)
    mc["hi_w"] = (mc["mc_hi"] - mc["mc_med"]).clip(lower=0)    # ½-ancho superior (MC)
    g = g.merge(mc[["cod_mpio", "lo_w", "hi_w"]], on="cod_mpio", how="left")
    g["lo_w"] = g["lo_w"].fillna(BANDA); g["hi_w"] = g["hi_w"].fillna(BANDA)   # municipio sin MC: ±15
    print(f"banda municipal: composición (MC transferencia) · ancho medio="
          f"{(g['lo_w'] + g['hi_w']).mean():.1f}pp")
    g["pred_lo"] = (g["pred_esp_r2"] - g["lo_w"]).clip(0, 100).round(1)
    g["pred_hi"] = (g["pred_esp_r2"] + g["hi_w"]).clip(0, 100).round(1)
    return g.drop(columns=["lo_w", "hi_w"])


def escribir_resumen():
    """resumen.json nacional desde la distribución CV corregida (fuente única para el front).

    'punto' = mediana empírica de la distribución t(3); con la semilla fija de
    transporte_relativo.py coincide con el determinista (punto - sesgo) a 0.1pp (E6). La banda
    [lo, hi] es t-Student(gl=3), no Normal: con s_oos estimada sobre n=4 balotajes, la t refleja
    la incertidumbre de muestreo de esa std (ver ADR-003).
    """
    cv = pd.read_parquet(fuente("pronostico_2026_cv.parquet"))["share_R"].values
    pwin = float((cv > 0.5).mean())
    ql, qm, qh = (np.quantile(cv, [0.025, 0.5, 0.975]) * 100)
    r = {"punto": round(float(qm), 1), "lo": round(float(ql), 1), "hi": round(float(qh), 1),
         "p_victoria": int(round(100 * pwin)), "n_balotajes": 4,
         "motor": "parsimonioso (transporte calibrado por CV, banda t-Student gl=3)"}
    json.dump(r, open(WEB / "resumen.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"resumen nacional: {r}")


def main():
    global USAR_LOCAL
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", action="store_true",
                    help="usar artefactos locales regenerados (data/interim, salida/despliegue) en vez de R2")
    USAR_LOCAL = ap.parse_args().local
    print(f"[fuente] {'LOCAL (artefactos en disco)' if USAR_LOCAL else 'R2 (remoto)'}")
    WEB.mkdir(parents=True, exist_ok=True)

    # 1) puntos de votación 2026 (puestos con coords + censo)
    pu = pd.read_parquet(fuente("puestos_2026.parquet"))
    pu = pu[(pu["lat"].between(-5, 16)) & (pu["lon"].between(-82, -66))].copy()
    pu["censo"] = pu["censo"].fillna(0).astype(int)
    feats = [{"type": "Feature",
              "geometry": {"type": "Point", "coordinates": [round(float(r.lon), 4), round(float(r.lat), 4)]},
              "properties": {"mun": r.mun_nombre, "puesto": r.puesto_nombre, "censo": int(r.censo)}}
             for r in pu.itertuples()]
    json.dump({"type": "FeatureCollection", "features": feats},
              open(WEB / "puestos_2026.geojson", "w", encoding="utf-8"))
    print(f"puestos: {len(feats)} puntos · censo total {int(pu['censo'].sum()):,}")

    # 2) matrices de transferencia (nacional + cluster izquierda CL0 + cluster derecha CL4)
    rows = ["Finalista DER (R1)", "Finalista IZQ (R1)", "Elim. derecha", "Centro (Fajardo)", "Otros"]
    mats = {"rows": rows, "cols": ["→ De la Espriella", "→ Cepeda"],
            "nacional": matriz_prediccion_nacional(),   # LA matriz que produce el pronóstico (coherencia)
            # cluster_izq/der: ilustran que la transferencia DIFIERE por región (paso 06, descriptivo)
            "cluster_izq": matriz_media("cl_CL0.csv"),
            "cluster_der": matriz_media("cl_CL4.csv")}
    json.dump(mats, open(WEB / "matrices.json", "w", encoding="utf-8"))
    print("matrices: nacional / cluster izq (CL0) / cluster der (CL4)")

    # 2b) resumen nacional (single source of truth para las cifras del front)
    escribir_resumen()

    # 3) pronóstico por municipio con banda (regenera el geojson principal con lo/hi)
    g = gpd.read_parquet(fuente("pronostico_2026.parquet"))
    g = banda_municipal(g)            # pred_lo/pred_hi por municipio (banda de composición del MC)
    for c in ["esp_r1", "cep_r1", "paloma_r1", "fajardo_r1", "pred_esp_r2", "pred_cep_r2", "abstencion_pct"]:
        g[c] = g[c].round(1)
    # Geometría DANE COMPLETA (sin simplificar): el visor muestra los mismos polígonos que el
    # análisis (dim_territorio · 71.5k vértices). Antes se reducía ~18% con simplify(0.003).
    g = g[~g.geometry.is_empty & g.geometry.notna()]
    # Excluir exterior/CONSULADOS (cod 88xxx, dep "CONSULADOS") y placeholders sin código:
    # no son municipios colombianos (trampa documentada en AGENT.md). El choropleth y los
    # agregados nacionales son SOLO sobre municipios reales. Mantener San Andrés/Providencia
    # (que conservan su dep real) — el filtro es por dep "CONSULADOS", no por prefijo 88.
    n0 = len(g)
    g = g[(g["dep_nombre"] != "CONSULADOS") & (g["cod_mpio"].astype(str) != "empty")
          & g["pred_esp_r2"].notna()]
    print(f"exterior/placeholder excluidos: {n0 - len(g)} (quedan municipios colombianos)")
    # Escritura robusta: GDAL/to_file puede dejar RELLENO DE BYTES NULOS al sobrescribir un archivo
    # más grande (Windows) → JSON válido en dev (Vite lo tolera) pero roto en un host estático.
    # Escribimos a un temporal NUEVO y reemplazamos atómicamente; luego verificamos integridad.
    out = WEB / "pronostico_2026.geojson"
    tmp = out.with_suffix(".geojson.tmp")
    if tmp.exists():
        tmp.unlink()
    g.to_file(tmp, driver="GeoJSON")
    os.replace(tmp, out)                                  # reemplazo atómico (trunca el destino)
    raw = out.read_bytes()
    assert b"\x00" not in raw, "GeoJSON con bytes nulos tras escribir"
    json.loads(raw.decode("utf-8"))                       # parseo estricto (falla si hay basura)
    assert len(raw) == out.stat().st_size, "tamaño de archivo != contenido"
    print(f"pronóstico: {len(g)} municipios con banda lo/hi · {len(raw):,} bytes (íntegro)")

    # 3a) MISMO dato como GeoParquet display-ready → se sube a R2 y el visor lo lee con ParquetLayer
    # (SDK 5.0 beta). Lleva todo lo que renderers/popup necesitan, incluida la banda pred_lo/pred_hi.
    pqw = WEB / "pronostico_web.parquet"
    g.to_parquet(pqw, index=False)
    print(f"  parquet display-ready: {pqw.name} · {pqw.stat().st_size:,} bytes (subir a R2)")

    # 3b) límites DEPARTAMENTALES (disueltos del municipal) — jerarquía cartográfica:
    # el visor los dibuja como contorno claro sobre el mosaico municipal (auditoría A1).
    dep = g[["dep_nombre", "geometry"]].dissolve(by="dep_nombre").reset_index()
    outd = WEB / "departamentos_2026.geojson"
    tmpd = outd.with_suffix(".geojson.tmp")
    if tmpd.exists():
        tmpd.unlink()
    dep.to_file(tmpd, driver="GeoJSON")
    os.replace(tmpd, outd)
    rawd = outd.read_bytes()
    assert b"\x00" not in rawd, "departamentos con bytes nulos"
    json.loads(rawd.decode("utf-8"))
    print(f"departamentos: {len(dep)} límites · {len(rawd):,} bytes (íntegro)")
    print("[ok] artefactos web en web/public/data/")


if __name__ == "__main__":
    main()
