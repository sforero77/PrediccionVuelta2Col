#!/usr/bin/env python3
"""
INGESTA — Estelec 2006 (Visual FoxPro DBF) → parquet nivel municipio
====================================================================
Extrae el presidencial 2006 (Uribe reelegido en 1ª vuelta; SIN balotaje) del
software FoxPro "estelec". Datos en DBF; presidente = CODI_COR='03'.

OJO: CODI_CAN='999' es un TOTAL de control (no candidato) -> se excluye.
Códigos DIVIPOL (CODI_DEP + CODI_MUN), a validar contra los demás años.

Salida (misma forma que estadisticas_sqlite.py, para reusar el unificador):
  data/interim/historico/2006_R1/fact_resultado_municipio.parquet
  data/interim/historico/2006_R1/dim_candidato.parquet

Uso: python -m src.ingest.estelec_dbf
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd
import pyogrio

SRC = Path("data/raw/2006/datos")
OUT = Path("data/interim/historico/2006_R1")
CORP_PRES = "03"
EXCLUIR = {"999"}   # total de control, no es candidato


def main():
    tv = pyogrio.read_dataframe(SRC / "tb_votacion.dbf")
    pres = tv[(tv["CODI_COR"] == CORP_PRES) & (~tv["CODI_CAN"].isin(EXCLUIR))].copy()
    pres["cod_dep"] = pres["CODI_DEP"].astype(str).str.strip().str.zfill(2)
    pres["cod_mun"] = pres["CODI_MUN"].astype(str).str.strip().str.zfill(3)
    pres["cod_div"] = pres["cod_dep"] + pres["cod_mun"]
    pres["codcan"] = pres["CODI_CAN"].astype(str).str.strip().str.lstrip("0").replace("", "0")
    pres["votos"] = pd.to_numeric(pres["VOTA_CAN"], errors="coerce").fillna(0).astype(int)

    fact = (pres.groupby(["cod_div", "cod_dep", "codcan"], as_index=False)["votos"].sum()
                .rename(columns={"cod_dep": "cod_div_dpto"}))
    fact["codpar"] = None

    # nombres desde listas.dbf
    li = pyogrio.read_dataframe(SRC / "listas.dbf")
    lp = li[li["CODI_COR"] == CORP_PRES][["CODI_CAN", "NOMB_CAN", "APEL_CAN", "MOVI_POL"]].copy()
    lp["codcan"] = lp["CODI_CAN"].astype(str).str.strip().str.lstrip("0").replace("", "0")
    lp["nombre"] = (lp["NOMB_CAN"].fillna("").str.strip() + " " +
                    lp["APEL_CAN"].fillna("").str.strip()).str.strip()
    dimc = (lp[["codcan", "nombre", "MOVI_POL"]].drop_duplicates("codcan")
              .rename(columns={"MOVI_POL": "desc_partido"}))
    dimc = dimc[~dimc["codcan"].isin(EXCLUIR)]
    dimc["tipo"] = dimc["codcan"].map(lambda c: "especial" if c in ("996", "997", "998") else "candidato")

    OUT.mkdir(parents=True, exist_ok=True)
    fact[["cod_div", "cod_div_dpto", "codcan", "codpar", "votos"]].to_parquet(
        OUT / "fact_resultado_municipio.parquet", index=False)
    dimc.to_parquet(OUT / "dim_candidato.parquet", index=False)

    tot = fact.merge(dimc[["codcan", "nombre"]], on="codcan", how="left") \
              .groupby("nombre")["votos"].sum().sort_values(ascending=False)
    print(f"[2006 R1] municipios={fact['cod_div'].nunique()} filas={len(fact)} "
          f"total_votos={fact['votos'].sum():,}")
    print("          top: " + " | ".join(f"{k}={v:,}" for k, v in tot.head(4).items()))
    print(f"          ✔ -> {OUT}")


if __name__ == "__main__":
    main()
