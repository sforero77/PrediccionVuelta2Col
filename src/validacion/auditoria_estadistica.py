#!/usr/bin/env python3
"""
AUDITORÍA ESTADÍSTICA del pipeline de pronóstico — rigor antes de publicar
==========================================================================
Pruebas concretas sobre los puntos más frágiles:
  A. Cobertura del intervalo de predicción (SC-2) en el CV leave-one-out.
  B. Fragilidad de n=4: banda con t de Student (3 gl) vs Normal — la honesta.
  C. Sensibilidad al peso de 2010/2014 (¿el resultado depende de una elección editorial?).
  D. Fuga de información en el CV (candidatos repetidos entre balotajes → folds no independientes).
  E. Sensibilidad de la asignación de bloques (coding editorial).

Uso: python -m src.validacion.auditoria_estadistica
"""
from __future__ import annotations
import numpy as np, pandas as pd
from src.transporte.transporte_relativo import (
    matriz_rel, margenes, pred_share_R, parsimonioso_R, obs_share_R, mm,
    M, TODOS, VIEJOS, ANALOGOS, COLS, ROWS)

iR, iL = COLS.index("FIN_R"), COLS.index("FIN_L")


def nac(s, w): return float((s * w).sum())


def cv_errores(pesos_viejos=0.5):
    """Errores nacionales OOS del transporte y del parsimonioso (leave-one-out)."""
    rows = []
    for t in TODOS:
        obs, wv = obs_share_R(t); w = (wv / wv.sum())
        fuentes = [a for a in TODOS if a != t]
        pe = {a: (pesos_viejos if a in VIEJOS else 1.0) for a in fuentes}; tot = sum(pe.values())
        Mt = sum((pe[a] / tot) * matriz_rel(a) for a in fuentes)
        tran = pred_share_R(margenes(t), Mt).reindex(obs.index)
        pars = parsimonioso_R(t).reindex(obs.index)
        rows.append({"t": t, "obs": nac(obs, w), "tran": nac(tran, w), "pars": nac(pars, w)})
    d = pd.DataFrame(rows)
    d["e_tran"] = d["tran"] - d["obs"]; d["e_pars"] = d["pars"] - d["obs"]
    return d


def punto_2026(pesos_viejos=0.5):
    pe = {a: (pesos_viejos if a in VIEJOS else 1.0) for a in TODOS}; tot = sum(pe.values())
    Mbar = sum((pe[a] / tot) * matriz_rel(a) for a in TODOS)
    pr = mm(margenes(2026).values, Mbar.values)
    return pr[:, iR].sum() / (pr[:, iR].sum() + pr[:, iL].sum())


def main():
    from scipy.stats import t as tdist
    print("="*72); print("AUDITORÍA ESTADÍSTICA"); print("="*72)

    d = cv_errores(0.5)
    bias = d["e_tran"].mean(); s = d["e_tran"].std(ddof=1); n = len(d)
    print("\n[A] CV errores nacionales OOS (transporte):")
    print(d[["t", "obs", "tran", "pars", "e_tran", "e_pars"]].round(3).to_string(index=False))
    print(f"    sesgo={bias:+.3f}  std={s:.3f}  n={n}")

    # A. Cobertura: ¿el intervalo (de los OTROS folds) contiene cada obs?
    cob = 0
    for i in range(n):
        otros = d.drop(d.index[i])
        b = otros["e_tran"].mean(); sd = otros["e_tran"].std(ddof=1)
        lo, hi = d["tran"].iloc[i] - b - 1.96*sd, d["tran"].iloc[i] - b + 1.96*sd
        if lo <= d["obs"].iloc[i] <= hi: cob += 1
    print(f"\n[A] Cobertura empírica IC95% (leave-one-out): {cob}/{n}  (SC-2 pide ~95%; n minúsculo)")

    # B. n=4: banda Normal vs t(3)
    pt = punto_2026(0.5)
    z95, t95 = 1.96, float(tdist.ppf(0.975, df=n-1))
    print(f"\n[B] Fragilidad n=4 — punto 2026={100*pt:.1f}%, corregido={100*(pt-bias):.1f}%")
    for lbl, k in [("Normal(1.96)", z95), (f"t({n-1})={t95:.2f}", t95)]:
        lo, hi = 100*((pt-bias)-k*s), 100*((pt-bias)+k*s)
        pwin = 1 - tdist.cdf((0.5-(pt-bias))/s, df=n-1) if "t(" in lbl else None
        print(f"    {lbl:14s} IC95% [{lo:.1f}%, {hi:.1f}%]" + (f"  P(DER)={100*pwin:.0f}%" if pwin else ""))

    # C. sensibilidad al peso de 2010/2014
    print("\n[C] Sensibilidad al peso de 2010/2014 (punto corregido y P(DER) con t):")
    for pw in [0.0, 0.25, 0.5, 1.0]:
        dd = cv_errores(pw); bb = dd["e_tran"].mean(); ss = dd["e_tran"].std(ddof=1)
        ptw = punto_2026(pw); corr = ptw - bb
        pwin = 1 - tdist.cdf((0.5-corr)/ss, df=n-1)
        print(f"    peso={pw:.2f}: punto {100*ptw:.1f}% corregido {100*corr:.1f}%  P(DER)={100*pwin:.0f}%  (sesgo {bb:+.3f} std {ss:.3f})")

    # D. fuga: candidatos repetidos entre balotajes
    fin = pd.read_parquet("data/interim/prep/finalistas_r1_r2.parquet")
    rep = fin.groupby(fin["finalista"]).size()
    print("\n[D] Fuga en el CV — finalistas que se repiten entre balotajes:")
    print("    " + ", ".join(f"{k}×{v}" for k, v in rep[rep > 1].items()) if (rep > 1).any() else "ninguno")
    print("    → folds NO independientes (Petro en 2018/2022, Santos en 2010/2014) ⇒ el CV")
    print("      es optimista (menos info efectiva que n=4). Amenaza a declarar.")

    # E. sensibilidad de bloques: reclasificar Peñalosa 2014 y Pardo 2010 (centro→izq)
    import src.transporte.transporte_relativo as TR
    M_orig = {a: {k: dict(v) for k, v in M[a].items()} for a in M}
    TR.M[2014]["row"]["ENRIQUE PENALOSA"] = "ELIM_L"     # Verde/Peñalosa como izq
    TR.M[2010]["row"]["RAFAEL PARDO"] = "ELIM_L"          # Liberal/Pardo como izq
    dd = cv_errores(0.5); bb = dd["e_tran"].mean(); ss = dd["e_tran"].std(ddof=1)
    ptw = punto_2026(0.5); pwin = 1 - tdist.cdf((0.5-(ptw-bb))/ss, df=n-1)
    print(f"\n[E] Sensibilidad de bloques (Peñalosa/Pardo centro→izq): punto {100*ptw:.1f}% "
          f"corregido {100*(ptw-bb):.1f}%  P(DER)={100*pwin:.0f}%")
    for a in M: TR.M[a] = M_orig[a]                       # restaurar


if __name__ == "__main__":
    main()
