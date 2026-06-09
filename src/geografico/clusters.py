#!/usr/bin/env python3
"""
Clusters por PERFIL POLÍTICO de R1 (data-driven, no regiones administrativas)
=============================================================================
Agrupa municipios según su perfil de bloques en primera vuelta (qué tan finalista-derecha
vs finalista-izquierda vs centro). Transferible a 2026 (cada municipio 2026 cae en su cluster
por su propio R1). k-means MANUAL con einsum (el BLAS del env segfaulta en sklearn/matmul).
"""
from __future__ import annotations
from pathlib import Path
import numpy as np, pandas as pd
from src.transporte.transporte_relativo import margenes, TODOS

FEAT = ["FIN_R", "FIN_L", "ELIM_R", "ELIM_C", "ELIM_L", "OTHERS"]
OUT = Path("data/interim/geografico")


def perfil(anio):
    m = margenes(anio)[FEAT]
    s = m.div(m.sum(axis=1).replace(0, 1), axis=0)
    s.index = [f"{anio}|{c}" for c in s.index]
    return s


def kmeans_einsum(X, k, iters=100, seed=42):
    rng = np.random.default_rng(seed)
    C = X[rng.choice(len(X), k, replace=False)].copy()
    for _ in range(iters):
        xc = np.einsum("nd,kd->nk", X, C, optimize=False)        # sin BLAS
        d2 = (X**2).sum(1)[:, None] - 2*xc + (C**2).sum(1)[None, :]
        lab = d2.argmin(1)
        newC = np.array([X[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
        if np.allclose(newC, C):
            break
        C = newC
    wcss = float(np.take_along_axis(d2, lab[:, None], 1).sum())
    return lab, C, wcss


def construir(k=5, seed=42):
    allf = pd.concat([perfil(a) for a in TODOS] + [perfil(2026)])
    X = allf[FEAT].values
    lab, C, _ = kmeans_einsum(X, k, seed=seed)
    allf["cl"] = lab
    allf[["cl"]].to_parquet(OUT / "clusters_perfil.parquet")
    return allf, C


if __name__ == "__main__":
    allf = pd.concat([perfil(a) for a in TODOS] + [perfil(2026)])
    X = allf[FEAT].values
    print("Elbow (WCSS) por k:")
    for k in [3, 4, 5, 6, 7]:
        _, _, w = kmeans_einsum(X, k)
        print(f"  k={k}: WCSS={w:.1f}")
    allf, C = construir(5)
    print("\nPerfil medio por cluster (% shares R1) — k=5:")
    print((allf.groupby("cl")[FEAT].mean()*100).round(0).astype(int).to_string())
    print("\ntamaño por cluster:", allf["cl"].value_counts().sort_index().to_dict())
    # composición 2026 por cluster
    a26 = allf[allf.index.str.startswith("2026|")]
    print("municipios 2026 por cluster:", a26["cl"].value_counts().sort_index().to_dict())
