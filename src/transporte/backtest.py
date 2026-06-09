#!/usr/bin/env python3
"""
FASE 5 · BACKTEST — ¿el EI-transporte le gana al parsimonioso? (SC-1, go/no-go)
==============================================================================
Leave-one-out entre los balotajes ANÁLOGOS a 2026 (2018, 2022; ambos izq-vs-der):
predecir la R2 del balotaje objetivo transportando la matriz de bloques del OTRO,
y comparar contra (a) lo observado y (b) el parsimonioso. El de menor MAE se preferiría;
empate → parsimonioso.

Uso: python -m src.transporte.backtest
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
from src.transporte.transporte import matriz_bloques, ROLES, ROW_ROLES, COL_ROLES

PREP = Path("data/interim/prep")
FACTOP = PREP / "fact_opciones_municipio.parquet"


def mm(A, B):  # producto matricial sin BLAS (el env segfaulta en matmul)
    return np.einsum("ij,jk->ik", A.astype(float), B.astype(float), optimize=False)


def bloc_margins(anio: int) -> pd.DataFrame:
    """R1 del balotaje por municipio × ROL de bloque (votos)."""
    fo = pd.read_parquet(FACTOP)
    g = fo[fo["eleccion_id"] == f"{anio}_R1"].copy()
    g["rol"] = g["opcion"].map(ROLES[anio]["row"])
    g = g[g["rol"].notna()]
    piv = g.pivot_table(index="cod_mpio", columns="rol", values="votos", aggfunc="sum", fill_value=0)
    for r in ROW_ROLES:
        if r not in piv.columns:
            piv[r] = 0.0
    return piv[ROW_ROLES].astype(float)


def obs_r2_share_der(anio: int) -> pd.Series:
    """Cuota R2 observada del finalista de DERECHA (sobre los 2 finalistas), por municipio."""
    r2 = pd.read_parquet(PREP / f"balotaje_{anio}_R2.parquet")
    cmap = ROLES[anio]["col"]
    der = [c for c in r2.columns if cmap.get(c) == "FIN_DER"][0]
    izq = [c for c in r2.columns if cmap.get(c) == "FIN_IZQ"][0]
    s = r2[der] / (r2[der] + r2[izq])
    s.index = r2.index
    return s


def parsimonioso_share_der(anio: int) -> pd.Series:
    """Cuota R2 predicha del finalista DER = su cuota R1 renormalizada sobre los 2 finalistas."""
    r1 = pd.read_parquet(PREP / f"balotaje_{anio}_R1.parquet")
    # nombres R1 de los finalistas (de ROLES col→ pero R1 usa otros nombres) via finalistas
    fin = pd.read_parquet(PREP / "finalistas_r1_r2.parquet")
    fin = fin[fin["anio"] == anio]
    # bloque de cada finalista por su nombre R2
    cmap = ROLES[anio]["col"]
    der_r2 = [c for c in cmap if cmap[c] == "FIN_DER"][0]
    izq_r2 = [c for c in cmap if cmap[c] == "FIN_IZQ"][0]
    der_r1 = fin[fin["finalista"].str.contains(der_r2.split()[-1])]["r1_candidato"].iloc[0]
    izq_r1 = fin[fin["finalista"].str.contains(izq_r2.split()[-1])]["r1_candidato"].iloc[0]
    s = r1[der_r1] / (r1[der_r1] + r1[izq_r1])
    s.index = r1.index
    return s


def transporte_share_der(target: int, source: int) -> pd.Series:
    """Cuota R2 DER predicha transportando la matriz de bloques de `source` al R1 de `target`."""
    base = matriz_bloques(source)                      # ROW×COL proporciones
    marg = bloc_margins(target)                        # muni×ROW
    pred = mm(marg.values, base.values)                # muni×COL
    pred = pd.DataFrame(pred, index=marg.index, columns=COL_ROLES)
    s = pred["FIN_DER"] / (pred["FIN_DER"] + pred["FIN_IZQ"])
    return s


def evaluar(target: int, source: int) -> dict:
    obs = obs_r2_share_der(target)
    pars = parsimonioso_share_der(target).reindex(obs.index)
    tran = transporte_share_der(target, source).reindex(obs.index)
    r2 = pd.read_parquet(PREP / f"balotaje_{target}_R2.parquet")
    cmap = ROLES[target]["col"]
    der = [c for c in r2.columns if cmap.get(c) == "FIN_DER"][0]
    izq = [c for c in r2.columns if cmap.get(c) == "FIN_IZQ"][0]
    w = (r2[der] + r2[izq]); w = (w / w.sum()).reindex(obs.index)
    nac_obs = float((obs * w).sum())
    return {
        "target": target, "source": source,
        "MAE_parsimonioso": round(float((pars - obs).abs().mul(w).sum()), 4),
        "MAE_transporte":   round(float((tran - obs).abs().mul(w).sum()), 4),
        "nac_obs_DER": round(100 * nac_obs, 1),
        "nac_pars_DER": round(100 * float((pars * w).sum()), 1),
        "nac_tran_DER": round(100 * float((tran * w).sum()), 1),
        "gana_real": "DER" if nac_obs > 0.5 else "IZQ",
    }


def main():
    pares = [(2022, 2018), (2018, 2022)]
    res = pd.DataFrame([evaluar(t, s) for t, s in pares])
    pd.set_option("display.width", 200)
    print(res.to_string(index=False))
    print("\n[SC-1 · backtest]")
    mp = res["MAE_parsimonioso"].mean(); mt = res["MAE_transporte"].mean()
    print(f" - MAE ponderado medio: parsimonioso={mp:.4f}  transporte={mt:.4f}")
    print(f" - veredicto: {'EI-TRANSPORTE gana' if mt < mp else 'PARSIMONIOSO gana o empata (→ parsimonioso)'}")
    for _, r in res.iterrows():
        for k, lbl in [("nac_pars_DER", "parsimonioso"), ("nac_tran_DER", "transporte")]:
            ok = (r[k] > 50) == (r["nac_obs_DER"] > 50)
            print(f"   {r['target']} {lbl}: DER {r[k]}% (real {r['nac_obs_DER']}%) ganador {'✓' if ok else '✗'}")


if __name__ == "__main__":
    main()
