#!/usr/bin/env python3
"""
VALIDACIÓN — todos los años (2006–2026) sobre el dataset unificado
==================================================================
Carga el histórico unificado + 2026 y reporta por elección: municipios, candidatos
reales, total de votos, ganador y 2º (sobre válidos), cobertura de nombres (salud del
cruce inter-año) y CHEQUEO contra el ganador oficial conocido.

Uso: python -m src.model.validar_anios
"""
from __future__ import annotations
import re
from pathlib import Path
import pandas as pd

UNIF = Path("data/interim/unificado/fact_votos_municipio.parquet")
DOSE = Path("data/interim/2026/resultados_municipio_2026r1.parquet")

ESPECIAL = re.compile(r"BLANCO|NULO|NO MARCAD|^Blancos$|^Nulos$|PROMOTOR", re.I)

# ganador oficial esperado (apellido clave) por elección
ESPERADO = {
    "2006_R1": "URIBE", "2010_R1": "SANTOS", "2010_R2": "SANTOS",
    "2014_R1": "ZULUAGA", "2014_R2": "SANTOS", "2018_R1": "DUQUE", "2018_R2": "DUQUE",
    "2022_R1": "PETRO", "2022_R2": "PETRO", "2026_R1": "ESPRIELLA",
}


def cargar() -> pd.DataFrame:
    h = pd.read_parquet(UNIF)[["eleccion_id", "anio", "ronda", "cod_mpio",
                               "candidato", "votos", "mun_nombre"]]
    d = pd.read_parquet(DOSE)
    d = d.rename(columns={})[["eleccion_id", "anio", "ronda", "cod_mpio", "candidato", "votos"]]
    d["mun_nombre"] = None
    return pd.concat([h, d], ignore_index=True)


def main():
    df = cargar()
    filas = []
    for eid, g in df.groupby("eleccion_id"):
        reales = g[~g["candidato"].fillna("").str.contains(ESPECIAL)]
        por_can = reales.groupby("candidato")["votos"].sum().sort_values(ascending=False)
        validos = int(reales["votos"].sum())   # aprox válidos = candidatos reales
        g1, v1 = por_can.index[0], int(por_can.iloc[0])
        g2, v2 = (por_can.index[1], int(por_can.iloc[1])) if len(por_can) > 1 else ("", 0)
        cob = 100 * g["mun_nombre"].notna().mean() if eid != "2026_R1" else 100.0
        esp = ESPERADO.get(eid, "")
        ok = esp in g1.upper()
        filas.append({
            "eleccion": eid, "municipios": g["cod_mpio"].nunique(),
            "cand_reales": reales["candidato"].nunique(),
            "total_votos": int(g["votos"].sum()),
            "ganador": g1, "pct_g": round(100 * v1 / validos, 1),
            "segundo": g2, "pct_2": round(100 * v2 / validos, 1),
            "cobertura_nombres": round(cob, 1),
            "esperado": esp, "OK": "✔" if ok else "✗",
        })
    res = pd.DataFrame(filas)
    pd.set_option("display.width", 200)
    print(res.to_string(index=False))
    print(f"\nElecciones: {len(res)}  |  ganador correcto: {(res['OK']=='✔').sum()}/{len(res)}")
    if (res["OK"] != "✔").any():
        print("⚠ revisar:", res[res["OK"] != "✔"]["eleccion"].tolist())


if __name__ == "__main__":
    main()
