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
import os, sys, json
_proj = os.path.join(sys.prefix, "Library", "share", "proj")
if os.path.isfile(os.path.join(_proj, "proj.db")):
    os.environ["PROJ_DATA"] = _proj; os.environ["PROJ_LIB"] = _proj
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from src.transporte.transporte_relativo import ROWS, COLS, TODOS

WEB = Path("web/public/data"); GEO = Path("data/interim/geografico")
BANDA = 15.0   # semi-ancho ~95% nacional (n=4), aplicado como ilustración por municipio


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


def main():
    WEB.mkdir(parents=True, exist_ok=True)

    # 1) puntos de votación 2026 (puestos con coords + censo)
    pu = pd.read_parquet("data/interim/2026/puestos_2026.parquet")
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
            "nacional": matriz_media("nac_NACIONAL.csv"),
            "cluster_izq": matriz_media("cl_CL0.csv"),
            "cluster_der": matriz_media("cl_CL4.csv")}
    json.dump(mats, open(WEB / "matrices.json", "w", encoding="utf-8"))
    print("matrices: nacional / cluster izq (CL0) / cluster der (CL4)")

    # 3) pronóstico por municipio con banda (regenera el geojson principal con lo/hi)
    g = gpd.read_parquet("salida/despliegue/pronostico_2026.parquet")
    g["pred_lo"] = (g["pred_esp_r2"] - BANDA).clip(0, 100).round(1)
    g["pred_hi"] = (g["pred_esp_r2"] + BANDA).clip(0, 100).round(1)
    for c in ["esp_r1", "cep_r1", "paloma_r1", "fajardo_r1", "pred_esp_r2", "pred_cep_r2", "abstencion_pct"]:
        g[c] = g[c].round(1)
    g["geometry"] = g.geometry.simplify(0.003)
    g = g[~g.geometry.is_empty & g.geometry.notna()]
    # Excluir exterior/CONSULADOS (cod 88xxx, dep "CONSULADOS") y placeholders sin código:
    # no son municipios colombianos (trampa documentada en AGENT.md). El choropleth y los
    # agregados nacionales son SOLO sobre municipios reales. Mantener San Andrés/Providencia
    # (que conservan su dep real) — el filtro es por dep "CONSULADOS", no por prefijo 88.
    n0 = len(g)
    g = g[(g["dep_nombre"] != "CONSULADOS") & (g["cod_mpio"].astype(str) != "empty")
          & g["pred_esp_r2"].notna()]
    print(f"exterior/placeholder excluidos: {n0 - len(g)} (quedan municipios colombianos)")
    g.to_file(WEB / "pronostico_2026.geojson", driver="GeoJSON")
    print(f"pronóstico: {len(g)} municipios con banda lo/hi")
    print("✔ artefactos web en web/public/data/")


if __name__ == "__main__":
    main()
