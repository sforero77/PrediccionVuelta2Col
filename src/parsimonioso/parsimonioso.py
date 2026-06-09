#!/usr/bin/env python3
"""
FASE 4 · Motor PARSIMONIOSO (co-primario) — cuotas R1 → R2
==========================================================
Baseline genérico y sin parámetros: la cuota R2 de cada finalista (sobre los dos
finalistas) = su cuota R1 renormalizada sobre esos dos. Equivale a repartir el voto
de los eliminados en proporción a la fuerza R1 de cada finalista. La literatura (128
elecciones) muestra que es muy difícil de batir; el EI-transporte debe superarlo (SC-1).

Evaluación in-sample: predice la cuota R2 por municipio y la compara con la observada.
(El backtest fuera de muestra es Fase 5.)

Salida: data/interim/parsimonioso/pred_<anio>.parquet + resumen
Uso: python -m src.parsimonioso.parsimonioso
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

PREP = Path("data/interim/prep")
OUT = Path("data/interim/parsimonioso")
BALOTAJES = [2010, 2014, 2018, 2022]


def finalistas(anio: int) -> tuple[tuple[str, str], tuple[str, str]]:
    """Devuelve ((r1_col_F1, r2_col_F1), (r1_col_F2, r2_col_F2)) por balotaje."""
    f = pd.read_parquet(PREP / "finalistas_r1_r2.parquet")
    f = f[f["anio"] == anio]
    return tuple((r["r1_candidato"], r["finalista"]) for _, r in f.iterrows())


def predecir(anio: int) -> dict:
    r1 = pd.read_parquet(PREP / f"balotaje_{anio}_R1.parquet")
    r2 = pd.read_parquet(PREP / f"balotaje_{anio}_R2.parquet")
    (f1r1, f1r2), (f2r1, f2r2) = finalistas(anio)

    # votos R1 y R2 de cada finalista por municipio
    a = r1[f1r1].astype(float); b = r1[f2r1].astype(float)
    A = r2[f1r2].astype(float); B = r2[f2r2].astype(float)

    # predicción parsimoniosa: cuota R1 renormalizada sobre los 2 finalistas
    pred_F1 = a / (a + b)
    obs_F1 = A / (A + B)
    df = pd.DataFrame({"cod_mpio": r1.index, "pred_F1": pred_F1.values,
                       "obs_F1": obs_F1.values,
                       "votos_R2": (A + B).values}).dropna()
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT / f"pred_{anio}.parquet", index=False)

    err = (df["pred_F1"] - df["obs_F1"]).abs()
    w = df["votos_R2"] / df["votos_R2"].sum()
    # ganador nacional observado vs predicho (renormalizado a válidos de los 2)
    nat_pred = (df["pred_F1"] * df["votos_R2"]).sum() / df["votos_R2"].sum()
    nat_obs = (df["obs_F1"] * df["votos_R2"]).sum() / df["votos_R2"].sum()
    return {"anio": anio, "F1": f1r2, "F2": f2r2,
            "MAE_muni": round(err.mean(), 4),
            "MAE_pond": round((err * w).sum(), 4),
            "nac_pred_F1": round(100 * nat_pred, 1),
            "nac_obs_F1": round(100 * nat_obs, 1),
            "acierta_ganador": (nat_pred > 0.5) == (nat_obs > 0.5)}


def main():
    res = [predecir(a) for a in BALOTAJES]
    rep = pd.DataFrame(res)
    print(rep.to_string(index=False))
    print(f"\n[parsimonioso · in-sample]")
    print(f" - MAE municipal medio: {rep['MAE_muni'].mean():.4f} | ponderado: {rep['MAE_pond'].mean():.4f}")
    print(f" - acierta ganador nacional: {rep['acierta_ganador'].sum()}/{len(rep)}")
    OUT.mkdir(parents=True, exist_ok=True)
    rep.to_csv(OUT / "resumen_parsimonioso.csv", index=False)
    print(f"✔ -> {OUT}/pred_<anio>.parquet + resumen_parsimonioso.csv")


if __name__ == "__main__":
    main()
