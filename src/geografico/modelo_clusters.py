#!/usr/bin/env python3
"""
MODELO por CLUSTER de perfil R1 (data-driven) — CV justo vs nacional y pronóstico 2026
======================================================================================
¿Agrupar por perfil político de 1ª vuelta (clusters geográficos data-driven) mejora la
predicción vs una matriz nacional? CV leave-one-out, mismo nivel-bloque (apples-to-apples).
"""
from __future__ import annotations
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import t as tdist
from src.transporte.transporte_relativo import margenes, mm, ROWS, COLS, TODOS, VIEJOS
from src.geografico.regiones import r2_blocs

GEO = Path("data/interim/geografico"); iR, iL = COLS.index("FIN_R"), COLS.index("FIN_L")
CL = pd.read_parquet(GEO / "clusters_perfil.parquet")["cl"]
CLUSTERS = [0, 1, 2, 3, 4]


def _alinea(m):
    T = pd.DataFrame(0.0, index=ROWS, columns=COLS)
    for r in m.index:
        for c in m.columns:
            if r in ROWS and c in COLS:
                T.loc[r, c] = m.loc[r, c]
    return T.div(T.sum(axis=1).replace(0, 1), axis=0)


def matriz_cluster(anio, k):
    f = GEO / str(anio) / f"cl_CL{k}.csv"
    return _alinea(pd.read_csv(f, index_col=0)) if f.exists() else None


def matriz_nac(anio):
    f = GEO / str(anio) / "nac_NACIONAL.csv"
    return _alinea(pd.read_csv(f, index_col=0)) if f.exists() else None


def cluster_de(anio, cods):
    return pd.Series([int(CL.get(f"{anio}|{c}", -1)) for c in cods], index=cods)


def pred_cluster(anio_marg, fuentes, clseries, pesos=None):
    marg = anio_marg
    out = pd.Series(np.nan, index=marg.index)
    for k in CLUSTERS:
        Ms = [(matriz_cluster(a, k), a) for a in fuentes]
        Ms = [(m, a) for m, a in Ms if m is not None]
        if not Ms:
            continue
        if pesos is None:
            pesos = {a: 1.0 for a in fuentes}
        tot = sum(pesos[a] for _, a in Ms)
        T = sum((pesos[a] / tot) * m for m, a in Ms)
        idx = marg.index[clseries.reindex(marg.index).values == k]
        if len(idx) == 0:
            continue
        pr = mm(marg.loc[idx].values, T.values)
        out.loc[idx] = pr[:, iR] / (pr[:, iR] + pr[:, iL])
    return out


def main():
    print("=== CV: CLUSTER (perfil R1, data-driven) vs NACIONAL — mismo nivel-bloque ===")
    en, ec, rows = [], [], []
    for t in TODOS:
        r2 = r2_blocs(t); obs = r2["FIN_R"] / (r2["FIN_R"] + r2["FIN_L"])
        w = (r2["FIN_R"] + r2["FIN_L"]); w = w / w.sum()
        fuentes = [a for a in TODOS if a != t]
        marg = margenes(t).reindex(obs.index)
        Mn = sum(matriz_nac(a) for a in fuentes) / len(fuentes)
        prn = mm(marg.values, Mn.values); pn = pd.Series(prn[:, iR]/(prn[:, iR]+prn[:, iL]), index=marg.index)
        cls = cluster_de(t, list(marg.index))
        pc = pred_cluster(marg.dropna(), fuentes, cls).reindex(obs.index)
        ok = pn.notna() & pc.notna() & obs.notna()
        en_ = float(((pn[ok]-obs[ok]).abs()*w[ok]).sum()/w[ok].sum())
        ec_ = float(((pc[ok]-obs[ok]).abs()*w[ok]).sum()/w[ok].sum())
        en.append(en_); ec.append(ec_)
        nac_pc = float((pc[ok]*w[ok]).sum()/w[ok].sum())
        rows.append({"t": t, "obs": round(100*float((obs*w).sum()), 1),
                     "cluster_pred": round(100*nac_pc, 1),
                     "MAE_nac": round(en_, 4), "MAE_cluster": round(ec_, 4),
                     "err_nac_share": float((obs*w).sum()) - nac_pc * 0 + 0})  # placeholder
    df = pd.DataFrame(rows)
    df["err_cluster"] = (df["cluster_pred"] - df["obs"]) / 100
    print(df[["t", "obs", "cluster_pred", "MAE_nac", "MAE_cluster"]].to_string(index=False))
    print(f" MEDIA  MAE_nac={np.mean(en):.4f}  MAE_cluster={np.mean(ec):.4f}")
    mejora = np.mean(ec) < np.mean(en) - 0.002
    print(f" VEREDICTO: {'✅ CLUSTER MEJORA' if mejora else '❌ cluster no mejora claramente'}")

    # pronóstico 2026 por cluster, banda con error OOS del cluster (t, n=4)
    bias = df["err_cluster"].mean(); s = df["err_cluster"].std(ddof=1); n = len(df)
    m26 = margenes(2026); cls26 = cluster_de(2026, list(m26.index))
    pesos = {a: 0.5 if a in VIEJOS else 1.0 for a in TODOS}
    pred = pred_cluster(m26, TODOS, cls26, pesos)
    masa = m26[["FIN_R", "FIN_L", "ELIM_R", "ELIM_C", "OTHERS"]].sum(axis=1)
    ok = pred.notna()
    punto = float((pred[ok]*masa[ok]).sum()/masa[ok].sum())
    corr = punto - bias; t95 = float(tdist.ppf(0.975, df=n-1))
    pwin = 1 - tdist.cdf((0.5 - corr) / s, df=n-1)
    print(f"\n=== PRONÓSTICO 2026 por CLUSTER ===")
    print(f"punto {100*punto:.1f}%  corregido {100*corr:.1f}%  (sesgo {bias:+.3f} std {s:.3f})")
    print(f"P(De la Espriella) = {100*pwin:.0f}%   IC95% t({n-1}) [{100*(corr-t95*s):.1f}%, {100*(corr+t95*s):.1f}%]")


if __name__ == "__main__":
    main()
