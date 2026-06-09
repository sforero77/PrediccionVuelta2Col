#!/usr/bin/env python3
"""
INGESTA — ConVotoEst 2010 (Access .mdb) → parquet nivel municipio
=================================================================
Extrae el presidencial 2010 (Santos vs Mockus) del software "ConVotoEst",
cuyo dato municipal vive en una base Access POR DEPARTAMENTO (33 + CONSULADOS).
La maestra (ConvotoEs.mdb) solo trae rollups nacionales -> se itera por depto.

Ronda por CORPORACION:  4 = PRESIDENTE 1era VUELTA ; 9 = PRESIDENTE 2da VUELTA.

Códigos: DIVIPOL Registraduría (DEPARTAMENTOS.CODIGO + MUNICIPIOS.CODIGO), los MISMOS
que 2014/2018/2022 (Guainía=50, Inírida=1). RESUMEN_MUNICIPIOS.MUNICIPIO es un ID compuesto
(prefijo 10..=R1, 50..=R2) que cruza con MUNICIPIOS.ID.

Salida (misma forma que estadisticas_sqlite.py, para reusar el unificador):
  data/interim/historico/2010_R{1,2}/fact_resultado_municipio.parquet
  data/interim/historico/2010_R{1,2}/dim_candidato.parquet
  data/interim/historico/2010_R{1,2}/reconciliacion.csv

Uso: python -m src.ingest.convotoest_access            # R1 y R2
"""
from __future__ import annotations
import glob
import os
from pathlib import Path

import pandas as pd
import pyodbc

DRV = "Microsoft Access Driver (*.mdb, *.accdb)"
DATA_DIR = Path("data/raw/_msi2010/Data")
OUT = Path("data/interim/historico")
CORP = {1: 4, 2: 9}   # ronda -> corporación


def _q(con, sql):
    cur = con.cursor(); cur.execute(sql)
    cols = [d[0] for d in cur.description]
    return pd.DataFrame.from_records(cur.fetchall(), columns=cols)


def _extraer_mdb(path: str, corp: int):
    """Devuelve (rows_list, cand_dict) de un .mdb de departamento para una corporación."""
    con = pyodbc.connect(f"DRIVER={{{DRV}}};DBQ={os.path.abspath(path)};")
    try:
        muni = _q(con, "SELECT ID, CODIGO, DEPARTAMENTO FROM MUNICIPIOS")
        dept = _q(con, "SELECT ID, CODIGO FROM DEPARTAMENTOS")
        rm = _q(con, f"SELECT MUNICIPIO, CANDIDATO, VOTACION FROM RESUMEN_MUNICIPIOS "
                     f"WHERE CORPORACION={corp}")
        cand = _q(con, f"SELECT CODIGO, NOMBRE, PARTIDO FROM CANDIDATOS WHERE CORPORACION={corp}")
    finally:
        con.close()

    mu = {int(r.ID): (int(r.CODIGO), int(r.DEPARTAMENTO)) for r in muni.itertuples()}
    de = {int(r.ID): int(r.CODIGO) for r in dept.itertuples()}
    cmap = {str(r.CODIGO): (str(r.NOMBRE).strip(), str(r.PARTIDO)) for r in cand.itertuples()}

    rows = []
    for r in rm.itertuples():
        mid = int(r.MUNICIPIO)
        if mid not in mu:
            continue
        cod_mun, dep_id = mu[mid]
        cod_dep = de.get(dep_id)
        if cod_dep is None:
            continue
        rows.append({"cod_div_dpto": f"{cod_dep:02d}",
                     "cod_div": f"{cod_dep:02d}{cod_mun:03d}",
                     "codcan": str(r.CANDIDATO),
                     "votos": int(r.VOTACION or 0)})
    return rows, cmap


def extraer_ronda(ronda: int) -> None:
    corp = CORP[ronda]
    eleccion_id = f"2010_R{ronda}"
    files = [f for f in glob.glob(str(DATA_DIR / "ConvotoEs_*.mdb"))]
    print(f"[2010] ronda {ronda} (corp {corp}) — {len(files)} bases de departamento")

    allrows, cand = [], {}
    for f in files:
        rows, cmap = _extraer_mdb(f, corp)
        allrows += rows
        cand.update(cmap)

    df = pd.DataFrame(allrows)
    # agregar (puede haber duplicados por circunscripción) a municipio x candidato
    df = (df.groupby(["cod_div", "cod_div_dpto", "codcan"], as_index=False)["votos"].sum())
    df["codpar"] = df["codcan"].map(lambda c: cand.get(c, ("", ""))[1])

    out = OUT / eleccion_id
    out.mkdir(parents=True, exist_ok=True)
    df[["cod_div", "cod_div_dpto", "codcan", "codpar", "votos"]].to_parquet(
        out / "fact_resultado_municipio.parquet", index=False)

    dimc = pd.DataFrame([{"codcan": k, "nombre": v[0], "desc_partido": None,
                          "tipo": "candidato" if k not in ("996", "997", "998") else "especial"}
                         for k, v in sorted(cand.items())])
    dimc.to_parquet(out / "dim_candidato.parquet", index=False)

    # reporte
    tot = df.merge(dimc[["codcan", "nombre"]], on="codcan", how="left") \
            .groupby("nombre")["votos"].sum().sort_values(ascending=False)
    print(f"       municipios={df['cod_div'].nunique()}  filas={len(df)}  "
          f"total_votos={df['votos'].sum():,}")
    print("       top: " + " | ".join(f"{k}={v:,}" for k, v in tot.head(4).items()))
    pd.DataFrame({"eleccion_id": [eleccion_id], "municipios": [df["cod_div"].nunique()],
                  "total_votos": [int(df["votos"].sum())]}).to_csv(out / "reconciliacion.csv", index=False)
    print(f"       ✔ -> {out}")


def main():
    for ronda in (1, 2):
        extraer_ronda(ronda)


if __name__ == "__main__":
    main()
