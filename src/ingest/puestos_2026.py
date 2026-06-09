#!/usr/bin/env python3
"""
INGESTA — Puestos de votación 2026 (DIVIPOLE) con censo y coordenadas
=====================================================================
Convierte el maestro DIVIPOLE 2026 (xlsx) a parquet limpio:
  - puntos de puesto con Latitud/Longitud (para georreferenciar / capa H3)
  - censo por puesto (Mujeres/Hombres/Total) -> agregable a municipio (abstención)

Códigos DIVIPOL (mismos que el histórico; NO DANE): ss=depto, mun, zona, puesto.

Salida:
  data/interim/2026/puestos_2026.parquet           # 1 fila por puesto (+ lat/lon, censo)
  data/interim/2026/censo_municipio_2026.parquet   # censo agregado a municipio

Uso: python -m src.ingest.puestos_2026
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

SRC = Path("data/raw/2026/DIVIPOLE_PRESIDENTE_31_MAYO.xlsx")
OUT = Path("data/interim/2026")


def cargar() -> pd.DataFrame:
    # columnas por POSICIÓN (el header trae 'zz' duplicado)
    raw = pd.read_excel(SRC, engine="openpyxl", header=0, dtype=str)
    cols = list(raw.columns)
    pos = {0: "cod_dep", 1: "cod_mun", 2: "cod_zona", 3: "cod_puesto",
           4: "dep_nombre", 5: "mun_nombre", 6: "puesto_nombre",
           7: "mujeres", 8: "hombres", 9: "censo", 10: "mesas_domingo",
           11: "comuna", 12: "direccion", 13: "lat", 14: "lon"}
    df = raw.iloc[:, list(pos)].copy()
    df.columns = list(pos.values())
    # códigos string con ceros a la izquierda (DIVIPOL)
    for c, w in [("cod_dep", 2), ("cod_mun", 3), ("cod_zona", 2), ("cod_puesto", 2)]:
        df[c] = df[c].astype(str).str.strip().str.zfill(w)
    df["cod_mpio"] = df["cod_dep"] + df["cod_mun"]
    for c in ["dep_nombre", "mun_nombre", "puesto_nombre", "direccion"]:
        df[c] = df[c].astype(str).str.strip()
    for c in ["mujeres", "hombres", "censo", "mesas_domingo", "lat", "lon"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = cargar()
    # validación mínima de coordenadas (Colombia aprox: lat 0..14, lon -82..-66; exterior fuera)
    en_col = df["lat"].between(-5, 16) & df["lon"].between(-82, -66)
    print(f"puestos={len(df)}  con_coord={df['lat'].notna().sum()}  "
          f"dentro_col={int(en_col.sum())}  fuera/exterior={int((~en_col & df['lat'].notna()).sum())}")
    df.to_parquet(OUT / "puestos_2026.parquet", index=False)

    muni = (df.groupby(["cod_mpio", "cod_dep", "dep_nombre", "mun_nombre"], as_index=False)
              .agg(censo=("censo", "sum"), mujeres=("mujeres", "sum"),
                   hombres=("hombres", "sum"), n_puestos=("cod_puesto", "count"),
                   mesas=("mesas_domingo", "sum")))
    muni.to_parquet(OUT / "censo_municipio_2026.parquet", index=False)
    print(f"municipios={len(muni)}  censo_total={int(muni['censo'].sum()):,}")
    print(f"✔ -> {OUT}/puestos_2026.parquet  +  censo_municipio_2026.parquet")


if __name__ == "__main__":
    main()
