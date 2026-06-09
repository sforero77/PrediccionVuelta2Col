#!/usr/bin/env python3
"""
FASE 3 · Paso 5 — Normalización e identidad de candidatos
=========================================================
(a) Normaliza nombres (sin tildes, mayúsculas).
(b) CRÍTICO: enlaza los 2 finalistas de R2 con su candidato de R1 en cada balotaje
    (insumo de la calibración EI: saber R1→R2 de cada finalista).
(c) persona_id entre años por apellido clave (Petro/Santos/Uribe... recurrentes).

Validación: cada balotaje debe enlazar EXACTAMENTE 2 finalistas; el candidato R1 enlazado
debe estar entre los más votados de R1. Se imprime finalista por finalista para auditar.

Salida: data/interim/prep/dim_candidato_unificado.parquet
        data/interim/prep/finalistas_r1_r2.parquet
Uso: python -m src.prep.normalizar_candidatos
"""
from __future__ import annotations
import re
import unicodedata
from pathlib import Path
import pandas as pd

OUT = Path("data/interim/prep")
UNIF = Path("data/interim/unificado/fact_votos_municipio.parquet")
DOSE = Path("data/interim/2026/resultados_municipio_2026r1.parquet")
ESPECIAL = re.compile(r"BLANCO|NULO|NO MARCAD|^Blancos$|^Nulos$|PROMOTOR", re.I)
# tokens no distintivos para el matching por apellido
STOP = {"DE", "LA", "LOS", "DEL", "Y", "SANTIAGO"}


def norm(s) -> str:
    if s is None or isinstance(s, float):
        return ""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return " ".join("".join(c if c.isalnum() else " " for c in s.upper()).split())


def tokens(s) -> set:
    return {t for t in norm(s).split() if t not in STOP and len(t) > 2}


def cargar() -> pd.DataFrame:
    h = pd.read_parquet(UNIF)[["eleccion_id", "anio", "ronda", "codcan", "candidato", "votos"]]
    d = pd.read_parquet(DOSE)[["eleccion_id", "anio", "ronda", "codcan", "candidato", "votos"]]
    df = pd.concat([h, d], ignore_index=True)
    df = df[~df["candidato"].fillna("").str.contains(ESPECIAL)]
    g = (df.groupby(["eleccion_id", "anio", "ronda", "codcan", "candidato"], as_index=False)
           ["votos"].sum())
    g["nombre_norm"] = g["candidato"].map(norm)
    return g


def enlazar_finalistas(cand: pd.DataFrame) -> pd.DataFrame:
    """Para cada balotaje, enlaza los 2 finalistas R2 con su candidato R1 por tokens."""
    out = []
    for anio in sorted(cand[cand["ronda"] == 2]["anio"].unique()):
        r1 = cand[(cand["anio"] == anio) & (cand["ronda"] == 1)]
        r2 = cand[(cand["anio"] == anio) & (cand["ronda"] == 2)]
        for _, f in r2.sort_values("votos", ascending=False).iterrows():
            ft = tokens(f["candidato"])
            # mejor candidato R1 por solape de tokens (apellido)
            r1 = r1.copy()
            r1["overlap"] = r1["candidato"].map(lambda c: len(tokens(c) & ft))
            best = r1.sort_values(["overlap", "votos"], ascending=False).iloc[0]
            out.append({
                "anio": anio,
                "finalista": f["nombre_norm"],
                "r2_codcan": f["codcan"], "r2_votos": int(f["votos"]),
                "r1_codcan": best["codcan"], "r1_candidato": best["nombre_norm"],
                "r1_votos": int(best["votos"]), "r1_overlap_tokens": int(best["overlap"]),
                "r1_rank": int((r1["votos"] > best["votos"]).sum() + 1),
            })
    return pd.DataFrame(out)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cand = cargar()

    # persona_id por apellido clave (último token significativo)
    cand["apellido_clave"] = cand["nombre_norm"].map(
        lambda s: ([t for t in s.split() if t not in STOP] or [""])[-1])
    pid = {a: i for i, a in enumerate(sorted(cand["apellido_clave"].unique()), 1)}
    cand["persona_id"] = cand["apellido_clave"].map(pid)
    cand.to_parquet(OUT / "dim_candidato_unificado.parquet", index=False)

    fin = enlazar_finalistas(cand)
    fin.to_parquet(OUT / "finalistas_r1_r2.parquet", index=False)

    print("=== Enlace finalista R2 → su candidato R1 (cada balotaje) ===")
    print(fin.to_string(index=False))

    # --- VALIDACIÓN crítica ---
    print("\n[validación]")
    cnt = fin.groupby("anio").size()
    ok2 = (cnt == 2).all()
    print(f" - cada balotaje enlaza exactamente 2 finalistas: {ok2}  ({cnt.to_dict()})")
    ok_ov = (fin["r1_overlap_tokens"] >= 1).all()
    print(f" - todos los enlaces comparten ≥1 token de apellido: {ok_ov}")
    ok_rank = (fin["r1_rank"] <= 3).all()
    print(f" - el R1 enlazado está entre los 3 más votados de R1: {ok_rank}  "
          f"(ranks: {sorted(fin['r1_rank'].unique())})")
    # personas recurrentes entre años (chequeo de identidad)
    rec = (cand.groupby("apellido_clave")["anio"].nunique().sort_values(ascending=False))
    print(f" - apellidos en ≥3 años (recurrentes): "
          f"{rec[rec>=3].to_dict()}")
    assert ok2 and ok_ov and ok_rank, "Validación de finalistas falló."
    print("✔ OK -> dim_candidato_unificado.parquet + finalistas_r1_r2.parquet")


if __name__ == "__main__":
    main()
