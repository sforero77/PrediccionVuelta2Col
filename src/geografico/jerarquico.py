#!/usr/bin/env python3
"""
MODELO JERÁRQUICO (empirical-Bayes) del transporte — banda más aterrizada y honesta
===================================================================================
Descompone la incertidumbre de cada celda de la matriz de bloques en:
  - s²  = ruido de estimación DENTRO de cada elección (se promedia al usar 4 matrices para 2026)
  - τ²  = variación de transporte ENTRE elecciones (NO se promedia → es la incertidumbre real)
La banda naive (4 errores nacionales) mezclaba ambas; al pasar a 2026 (media de 4) el ruido s²
debería cancelarse → banda más estrecha SIN dejar de ser honesta. τ² se estima con POOLING entre
celdas (estabiliza el estimador con n=4) y cola t(3) por el n pequeño.

Compara: banda naive vs jerárquica. OJO BLAS → einsum.

Uso: python -m src.geografico.jerarquico [--s 0.035] [--n 40000]
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import t as tdist
from src.transporte.transporte_relativo import margenes, ROWS, COLS
from src.geografico.modelo_regional import matriz_region  # no usado; mantiene import path

GEO = Path("data/interim/geografico"); TODOS = [2010, 2014, 2018, 2022]
iR, iL = COLS.index("FIN_R"), COLS.index("FIN_L")
SEED = 20260608


def nac_mat(anio):
    m = pd.read_csv(GEO / str(anio) / "nac_NACIONAL.csv", index_col=0)
    T = pd.DataFrame(0.0, index=ROWS, columns=COLS)
    for r in m.index:
        for c in m.columns:
            if r in ROWS and c in COLS:
                T.loc[r, c] = m.loc[r, c]
    return T.div(T.sum(axis=1).replace(0, 1), axis=0).values


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s", type=float, default=0.035, help="sd ruido estimación dentro-elección (bloque)")
    ap.add_argument("--n", type=int, default=40000)
    a = ap.parse_args(); rng = np.random.default_rng(SEED)
    s2 = a.s**2

    stack = np.stack([nac_mat(y) for y in TODOS])          # 4 × R × C
    mu = stack.mean(0)
    Vobs = stack.var(0, ddof=1)                            # varianza observada entre elecciones por celda
    tau2 = np.maximum(0.0, Vobs - s2)                      # quitar el ruido de estimación
    # POOLING jerárquico de τ² entre celdas (estabiliza con n=4): shrink hacia la media de filas activas
    activas = mu.sum(1) > 0.01
    tau2_pool = tau2[activas].mean()
    w = 0.5                                                # peso de shrink (EB simple)
    tau2_sh = w * tau2 + (1 - w) * tau2_pool
    # varianza predictiva para 2026 (usa media de 4 → el ruido de μ es (τ²+s²)/4)
    pred_sd = np.sqrt(tau2_sh + (tau2_sh + s2) / len(TODOS))

    marg = margenes(2026).values
    def share(T):
        T = np.clip(T, 0, None); rs = T.sum(1, keepdims=True)
        T = np.divide(T, rs, where=rs > 0, out=np.zeros_like(T))
        pr = np.einsum("ij,jk->ik", marg, T, optimize=False)
        return pr[:, iR].sum() / (pr[:, iR].sum() + pr[:, iL].sum())

    # --- MC jerárquico: cola t(3) por celda ---
    sh = np.empty(a.n)
    for i in range(a.n):
        noise = tdist.rvs(3, size=mu.shape, random_state=rng) * pred_sd
        sh[i] = share(mu + noise)
    # --- MC naive (banda anterior): t(3) sobre la varianza observada total (sin quitar s²) ---
    pred_sd_naive = np.sqrt(Vobs + Vobs / len(TODOS))
    shn = np.empty(a.n)
    for i in range(a.n):
        shn[i] = share(mu + tdist.rvs(3, size=mu.shape, random_state=rng) * pred_sd_naive)

    def resumen(x, lbl):
        q = np.quantile(x, [.025, .5, .975]) * 100
        p = (x > .5).mean()
        print(f"  {lbl:24s} P(DER)={100*p:>3.0f}%  mediana {q[1]:.1f}%  IC95% [{q[0]:.1f}%, {q[2]:.1f}%]  ancho {q[2]-q[0]:.1f}pp")

    print(f"=== Banda 2026: naive vs JERÁRQUICA (s={a.s}, pooling τ², cola t(3)) ===")
    resumen(shn, "naive (sobre-cuenta s²)")
    resumen(sh, "jerárquica")
    print(f"\n  τ² medio (transporte real) = {tau2_sh[activas].mean():.4f}  vs Vobs medio = {Vobs[activas].mean():.4f}")
    print(f"  → {100*(1-tau2_sh[activas].mean()/Vobs[activas].mean()):.0f}% de la 'varianza' naive era ruido de estimación")
    pd.DataFrame({"share_R": sh}).to_parquet(Path("data/interim/transporte") / "pronostico_2026_jerarquico.parquet", index=False)


if __name__ == "__main__":
    main()
