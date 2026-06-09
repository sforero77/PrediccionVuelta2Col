#!/usr/bin/env python3
"""
FASE 3 · Paso 3 — Agrupación "Others" (<3%) y opciones de la matriz
===================================================================
Práctica estándar EI (Klima et al.; Pavía): candidatos por debajo de ~3% del voto válido
se agrupan en "Others", uniformemente en TODAS las elecciones, para fijar dimensiones R×C
consistentes. Los finalistas NUNCA se agrupan. Blanco/nulo/no marcado quedan como categorías
especiales separadas (no son candidatos; abstención se trata como turnout en Fase 4).

Salida: data/interim/prep/fact_opciones_municipio.parquet
        (eleccion_id, anio, ronda, cod_mpio, opcion, tipo, votos)
Uso: python -m src.prep.agrupar_others
"""
from __future__ import annotations
import re
import unicodedata
from pathlib import Path
import pandas as pd

OUT = Path("data/interim/prep")
UNIF = Path("data/interim/unificado/fact_votos_municipio.parquet")
DOSE = Path("data/interim/2026/resultados_municipio_2026r1.parquet")
UMBRAL = 0.03
ESPECIAL = re.compile(r"BLANCO|NULO|NO MARCAD|^Blancos$|^Nulos$|PROMOTOR", re.I)


def norm(s):
    if s is None or isinstance(s, float):
        return ""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return " ".join("".join(c if c.isalnum() else " " for c in s.upper()).split())


def especial_label(s: str) -> str:
    n = norm(s)
    if "BLANCO" in n or "PROMOTOR" in n: return "VOTO_BLANCO"
    if "NO MARCAD" in n: return "NO_MARCADO"
    if "NULO" in n: return "VOTO_NULO"
    return "ESPECIAL"


def cargar():
    h = pd.read_parquet(UNIF)[["eleccion_id", "anio", "ronda", "cod_mpio", "candidato", "votos"]]
    d = pd.read_parquet(DOSE)[["eleccion_id", "anio", "ronda", "cod_mpio", "candidato", "votos"]]
    return pd.concat([h, d], ignore_index=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = cargar()
    df["es_especial"] = df["candidato"].fillna("").str.contains(ESPECIAL)
    df["cand_norm"] = df["candidato"].map(norm)

    # --- decisión de agrupación POR ELECCIÓN sobre share nacional de válidos (candidatos) ---
    reales = df[~df["es_especial"]]
    nat = reales.groupby(["eleccion_id", "cand_norm"])["votos"].sum().reset_index()
    tot = reales.groupby("eleccion_id")["votos"].sum().rename("tot_validos")
    nat = nat.merge(tot, on="eleccion_id")
    nat["share"] = nat["votos"] / nat["tot_validos"]
    nat["agrupar"] = nat["share"] < UMBRAL
    keep = nat.set_index(["eleccion_id", "cand_norm"])["agrupar"]

    # opcion: candidato si >=3%, "OTHERS" si <3%; especiales -> su etiqueta
    def opcion(r):
        if r["es_especial"]:
            return especial_label(r["candidato"])
        return "OTHERS" if keep.loc[(r["eleccion_id"], r["cand_norm"])] else r["cand_norm"]
    df["opcion"] = df.apply(opcion, axis=1)
    df["tipo"] = df["es_especial"].map({True: "especial", False: "candidato"})
    df.loc[df["opcion"] == "OTHERS", "tipo"] = "others"

    fact = (df.groupby(["eleccion_id", "anio", "ronda", "cod_mpio", "opcion", "tipo"],
                       as_index=False)["votos"].sum())
    fact.to_parquet(OUT / "fact_opciones_municipio.parquet", index=False)

    # --- VALIDACIÓN crítica ---
    fin = pd.read_parquet(OUT / "finalistas_r1_r2.parquet")
    finalistas = set(fin["finalista"]) | set(fin["r1_candidato"])
    print("=== opciones por elección (dimensión R y share de OTHERS) ===")
    rows = []
    for eid, g in df[~df["es_especial"]].groupby("eleccion_id"):
        ops = sorted(set(g.loc[g["opcion"] != "OTHERS", "opcion"]))
        others_sh = g.loc[g["opcion"] == "OTHERS", "votos"].sum() / g["votos"].sum()
        n_ops = len(ops) + (1 if (g["opcion"] == "OTHERS").any() else 0)
        rows.append({"eleccion": eid, "n_opciones_cand": n_ops,
                     "share_OTHERS": round(100*others_sh, 2),
                     "opciones": ", ".join(o.split()[-1] for o in ops)[:60]})
    rep = pd.DataFrame(rows)
    print(rep.to_string(index=False))

    print("\n[validación]")
    # V1: ningún finalista quedó agrupado en OTHERS
    agrup = nat[nat["agrupar"]]["cand_norm"]
    fin_agrupados = finalistas & set(agrup)
    print(f" - finalistas nunca agrupados en OTHERS: {len(fin_agrupados)==0}  "
          f"{'(' + str(fin_agrupados) + ')' if fin_agrupados else ''}")
    # V2: umbral uniforme (mismo 3% aplicado a todas)
    print(f" - umbral uniforme aplicado: {UMBRAL*100:.0f}% en {nat['eleccion_id'].nunique()} elecciones")
    # V3: conservación de votos (suma opciones == suma original por elección)
    cons = (fact.groupby("eleccion_id")["votos"].sum() ==
            df.groupby("eleccion_id")["votos"].sum())
    print(f" - votos conservados tras agrupar (sin pérdida): {cons.all()}")
    # V4: share OTHERS razonable (<20%)
    print(f" - share OTHERS máximo: {rep['share_OTHERS'].max():.1f}% (esperado < 20%)")
    assert len(fin_agrupados) == 0 and cons.all(), "Validación de OTHERS falló."
    print(f"✔ OK -> {OUT}/fact_opciones_municipio.parquet")


if __name__ == "__main__":
    main()
