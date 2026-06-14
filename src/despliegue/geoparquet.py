#!/usr/bin/env python3
"""
FASE 6 · Despliegue — GeoParquet final para ArcGIS
==================================================
Ensambla, por municipio: R1 2026, predicción R2 (cuota De la Espriella sobre válidos),
ganador predicho, cluster geográfico, código DANE y geometría. Salida GeoParquet (EPSG:4326).

OJO BLAS → einsum. Salida: salida/despliegue/pronostico_2026.parquet (GeoParquet)
Uso: python -m src.despliegue.geoparquet
"""
from __future__ import annotations
import os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # consola Windows cp1252 → no tumba prints unicode
except Exception:
    pass
# --- FIX PROJ (trampa conocida: PostGIS rompe pyproj). Apuntar al proj.db del env ANTES de geopandas ---
_proj = os.path.join(sys.prefix, "Library", "share", "proj")
if os.path.isfile(os.path.join(_proj, "proj.db")):
    os.environ["PROJ_DATA"] = _proj; os.environ["PROJ_LIB"] = _proj
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from src.transporte.transporte_relativo import margenes, matriz_rel, pred_share_R, TODOS, VIEJOS
from src.geografico.modelo_clusters import cluster_de

OUT = Path("salida/despliegue")
CLABEL = {0: "Bastion Cepeda (izq)", 1: "Competido leve-izq", 2: "Derecha+centro",
          3: "Derecha-eliminada", 4: "Bastion Espriella (der)"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # geometría + puente DANE (2026 dim_territorio)
    g = gpd.read_parquet("data/raw/2026/modelo_2026r1/dim_territorio.parquet")
    dep = g[g["nivel"] == "departamento"][["cod_reg", "cod_dane"]].rename(
        columns={"cod_reg": "cod_reg_dpto", "cod_dane": "dane_dpto"})
    mun = g[g["nivel"] == "municipio"][["cod_reg", "cod_dane", "cod_reg_dpto", "geometry"]].copy()
    mun = mun.merge(dep, on="cod_reg_dpto", how="left")
    mun["dane"] = mun["dane_dpto"].astype(str) + mun["cod_dane"].astype(str)
    mun = mun.rename(columns={"cod_reg": "cod_mpio"})

    # nombres + DANE oficial (crosswalk). El crosswalk trae el DANE ya corregido (OVERRIDE: San Andrés
    # 88001, Providencia 88564), que el dane compuesto de dim_territorio deja en NaN (D1).
    cw = pd.read_parquet("data/interim/prep/crosswalk_territorial.parquet")[
        ["cod_mpio", "dep_nombre", "mun_nombre", "dane"]].rename(columns={"dane": "dane_cw"})

    # R1 2026 por bloque (shares sobre candidatos)
    m26 = margenes(2026)
    cand = m26[["FIN_R", "FIN_L", "ELIM_R", "ELIM_C", "OTHERS"]]
    sh = cand.div(cand.sum(axis=1).replace(0, 1), axis=0)
    r1 = pd.DataFrame({"cod_mpio": m26.index,
                       "esp_r1": (100*sh["FIN_R"]).values, "cep_r1": (100*sh["FIN_L"]).values,
                       "paloma_r1": (100*sh["ELIM_R"]).values, "fajardo_r1": (100*sh["ELIM_C"]).values})

    # predicción R2 (cuota De la Espriella sobre los 2 finalistas) — motor PARSIMONIOSO / transporte,
    # el MISMO del veredicto nacional (50.2%), para coherencia mapa<->veredicto<->banda (auditoría M1/E3).
    # Los clusters se conservan SOLO como capa descriptiva "Geografía política" (cluster_label); ya NO
    # producen el pronóstico desplegado.
    pesos = {a: 0.5 if a in VIEJOS else 1.0 for a in TODOS}; tot = sum(pesos.values())
    Mbar = sum((pesos[a]/tot) * matriz_rel(a) for a in TODOS)
    pred = pred_share_R(margenes(2026), Mbar)                # cuota De la Espriella por municipio (fracción 0-1)
    cls26 = cluster_de(2026, list(m26.index))                # solo para la columna descriptiva cluster_label
    pr = pd.DataFrame({"cod_mpio": pred.index, "pred_esp_r2": (100*pred).values,
                       "cluster": cls26.reindex(pred.index).values})
    pr["cluster_label"] = pr["cluster"].map(CLABEL)
    pr["pred_cep_r2"] = 100 - pr["pred_esp_r2"]
    pr["ganador_pred"] = np.where(pr["pred_esp_r2"] > 50, "DE LA ESPRIELLA", "CEPEDA")

    # abstención/legitimidad (salida descriptiva separada) desde fact_territorio 2026
    ft = pd.read_parquet("data/raw/2026/modelo_2026r1/fact_territorio.parquet")
    ab = ft[ft["nivel"] == "municipio"][["cod_reg", "censo", "votantes", "pct_abstencion"]].rename(
        columns={"cod_reg": "cod_mpio", "pct_abstencion": "abstencion_pct"})

    # ensamblar
    df = mun.merge(cw, on="cod_mpio", how="left").merge(r1, on="cod_mpio", how="left")
    df = df.merge(pr, on="cod_mpio", how="left").merge(ab, on="cod_mpio", how="left")
    # D1 · preferir el DANE oficial del crosswalk donde exista (corrige San Andrés/Providencia);
    # fallback al compuesto de dim_territorio para el resto.
    df["dane"] = df["dane_cw"].where(df["dane_cw"].notna(), df["dane"])
    df = df[df.geometry.notna() & ~df.geometry.is_empty].set_crs(4326, allow_override=True)
    cols = ["cod_mpio", "dane", "dep_nombre", "mun_nombre", "esp_r1", "cep_r1",
            "paloma_r1", "fajardo_r1", "pred_esp_r2", "pred_cep_r2", "ganador_pred",
            "cluster", "cluster_label", "censo", "votantes", "abstencion_pct", "geometry"]
    gdf = gpd.GeoDataFrame(df[cols], geometry="geometry", crs="EPSG:4326")
    gdf.to_parquet(OUT / "pronostico_2026.parquet")

    # resumen nacional (ponderado por votos R1)
    masa = cand.sum(axis=1).reindex(pred.index)
    nac = float((pred * masa).sum() / masa.sum())
    n_esp = int((gdf["pred_esp_r2"] > 50).sum())
    print(f"✔ GeoParquet -> {OUT}/pronostico_2026.parquet  ({len(gdf)} municipios)")
    print(f"  Cuota nacional De la Espriella (válidos, punto): {100*nac:.1f}%")
    print(f"  Municipios donde gana De la Espriella: {n_esp}/{len(gdf)}")
    print(f"  Campos: {', '.join(c for c in cols if c!='geometry')}")
    print("  Para ArcGIS: colorear por 'pred_esp_r2' (divergente en 50) o 'cluster_label'.")


if __name__ == "__main__":
    main()
