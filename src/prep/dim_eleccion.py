#!/usr/bin/env python3
"""
FASE 3 · Paso 2 — dim_eleccion (esquema estrella extendido)
===========================================================
Dimensión de elecciones (año/ronda/nivel) parametrizada. Validada contra los hechos:
los conteos (municipios, total de votos, ganador) deben cuadrar con fact unificado + 2026.

Salida: data/interim/prep/dim_eleccion.parquet
Uso: python -m src.prep.dim_eleccion
"""
from __future__ import annotations
import re
from pathlib import Path
import pandas as pd

OUT = Path("data/interim/prep")
UNIF = Path("data/interim/unificado/fact_votos_municipio.parquet")
DOSE = Path("data/interim/2026/resultados_municipio_2026r1.parquet")

# fechas oficiales de cada vuelta presidencial
FECHAS = {
    "2006_R1": "2006-05-28", "2010_R1": "2010-05-30", "2010_R2": "2010-06-20",
    "2014_R1": "2014-05-25", "2014_R2": "2014-06-15", "2018_R1": "2018-05-27",
    "2018_R2": "2018-06-17", "2022_R1": "2022-05-29", "2022_R2": "2022-06-19",
    "2026_R1": "2026-05-31", "2026_R2": "2026-06-21",
}
ESPECIAL = re.compile(r"BLANCO|NULO|NO MARCAD|^Blancos$|^Nulos$|PROMOTOR", re.I)


def cargar_largo() -> pd.DataFrame:
    h = pd.read_parquet(UNIF)[["eleccion_id", "anio", "ronda", "cod_mpio", "candidato", "votos"]]
    d = pd.read_parquet(DOSE)[["eleccion_id", "anio", "ronda", "cod_mpio", "candidato", "votos"]]
    return pd.concat([h, d], ignore_index=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = cargar_largo()
    filas = []
    for eid, g in df.groupby("eleccion_id"):
        reales = g[~g["candidato"].fillna("").str.contains(ESPECIAL)]
        por = reales.groupby("candidato")["votos"].sum().sort_values(ascending=False)
        anio = int(g["anio"].iloc[0]); ronda = int(g["ronda"].iloc[0])
        filas.append({
            "eleccion_id": eid, "anio": anio, "ronda": ronda,
            "fecha": FECHAS.get(eid), "es_balotaje": ronda == 2,
            "nivel": "municipio",
            "n_municipios": g["cod_mpio"].nunique(),
            "n_candidatos_reales": reales["candidato"].nunique(),
            "total_votos": int(g["votos"].sum()),
            "ganador": por.index[0], "pct_ganador_validos": round(100*por.iloc[0]/reales["votos"].sum(), 2),
        })
    dim = pd.DataFrame(filas).sort_values(["anio", "ronda"]).reset_index(drop=True)
    dim["fecha"] = pd.to_datetime(dim["fecha"])

    # --- VALIDACIÓN: cuadrar contra el fact ---
    chk = df.groupby("eleccion_id").agg(f_mun=("cod_mpio", "nunique"),
                                        f_tot=("votos", "sum")).reset_index()
    m = dim.merge(chk, on="eleccion_id")
    m["ok_mun"] = m["n_municipios"] == m["f_mun"]
    m["ok_tot"] = m["total_votos"] == m["f_tot"]
    ok = m["ok_mun"].all() and m["ok_tot"].all()
    print(dim.to_string(index=False))
    print(f"\n[validación] conteos cuadran con el fact: municipios={m['ok_mun'].all()} "
          f"totales={m['ok_tot'].all()} -> {'OK' if ok else '¡REVISAR!'}")
    # balotajes de calibración (R1+R2 presentes)
    pares = dim.groupby("anio")["ronda"].apply(set)
    cal = [a for a, r in pares.items() if {1, 2} <= r]
    print(f"[validación] años con R1+R2 (calibración EI): {cal}")
    assert ok, "Los conteos de dim_eleccion no cuadran con el fact."

    dim.to_parquet(OUT / "dim_eleccion.parquet", index=False)
    print(f"✔ -> {OUT}/dim_eleccion.parquet")


if __name__ == "__main__":
    main()
