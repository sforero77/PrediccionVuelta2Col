#!/usr/bin/env python3
"""
FASE 6+ · MODELO REGIONAL — CV, pronóstico 2026 y re-test geográfico
====================================================================
Usa matrices de transferencia POR REGIÓN (calibrar_regiones.py) en vez de una nacional.
  - CV leave-one-out por balotaje: ¿el modelo regional reduce el error vs el nacional?
  - Moran's I del residual regional: ¿baja vs 0.637 (= capturamos geografía)?
  - Pronóstico 2026 por región → nacional, con banda calibrada por CV.

Uso: python -m src.geografico.modelo_regional
"""
from __future__ import annotations
from pathlib import Path
import numpy as np, pandas as pd
from src.transporte.transporte_relativo import margenes, mm, ROWS, COLS, TODOS, VIEJOS
from src.geografico.regiones import r2_blocs, region_de_municipio

GEO = Path("data/interim/geografico"); PREP = Path("data/interim/prep")
REGIONES = ["CARIBE", "ANDINA", "PACIFICA", "LLANOS_AMAZONIA"]
iR, iL = COLS.index("FIN_R"), COLS.index("FIN_L")


def matriz_region(anio, rr):
    """Carga la matriz de una región, alineada a ROWS×COLS (proporciones por fila)."""
    f = GEO / str(anio) / f"reg_{rr}.csv"
    if not f.exists():
        return None
    m = pd.read_csv(f, index_col=0)
    T = pd.DataFrame(0.0, index=ROWS, columns=COLS)
    for r in m.index:
        for c in m.columns:
            if r in ROWS and c in COLS:
                T.loc[r, c] = m.loc[r, c]
    rs = T.sum(axis=1).replace(0, 1)
    return T.div(rs, axis=0)


def matriz_region_media(rr, fuentes, pesos=None):
    Ms = [(matriz_region(a, rr), a) for a in fuentes]
    Ms = [(m, a) for m, a in Ms if m is not None]
    if not Ms:
        return None
    if pesos is None:
        pesos = {a: 1.0 for _, a in Ms}
    tot = sum(pesos[a] for _, a in Ms)
    return sum((pesos[a] / tot) * m for m, a in Ms)


def pred_share_regional(anio_margenes, fuentes, reg_series, pesos=None):
    """Aplica, por región, la matriz media de `fuentes` al R1 de `anio_margenes`."""
    marg = anio_margenes
    out = pd.Series(np.nan, index=marg.index)
    cache = {rr: matriz_region_media(rr, fuentes, pesos) for rr in REGIONES}
    for rr in REGIONES:
        idx = marg.index[reg_series.reindex(marg.index).values == rr]
        T = cache[rr]
        if T is None or len(idx) == 0:
            continue
        pr = mm(marg.loc[idx].values, T.values)
        out.loc[idx] = pr[:, iR] / (pr[:, iR] + pr[:, iL])
    return out


def cv_regional():
    reg = region_de_municipio()
    rows = []; resid = {}
    for t in TODOS:
        r2 = r2_blocs(t); obs = r2["FIN_R"] / (r2["FIN_R"] + r2["FIN_L"])
        w = (r2["FIN_R"] + r2["FIN_L"]); w = (w / w.sum())
        fuentes = [a for a in TODOS if a != t]
        pred = pred_share_regional(margenes(t).reindex(obs.index).dropna(), fuentes, reg)
        pred = pred.reindex(obs.index)
        ok = pred.notna() & obs.notna()
        e = float(((pred[ok] - obs[ok]).abs() * w[ok]).sum() / w[ok].sum())
        nac = lambda s: float((s[ok] * w[ok]).sum() / w[ok].sum())
        rows.append({"t": t, "obs": round(100*nac(obs), 1), "pred": round(100*nac(pred), 1),
                     "MAE_reg": round(e, 4)})
        resid[t] = (pred - obs)
    return pd.DataFrame(rows), resid


def main():
    reg = region_de_municipio()
    cv, resid = cv_regional()
    cv["err"] = (cv["pred"] - cv["obs"]) / 100
    print("=== CV REGIONAL (leave-one-out) ===")
    print(cv.to_string(index=False))
    print(f" MAE regional medio = {cv['MAE_reg'].mean():.4f}   (nacional candidato-nivel = 0.063)")
    bias = cv["err"].mean(); s = cv["err"].std(ddof=1)
    print(f" sesgo OOS={bias:+.3f}  std={s:.3f}")

    # Moran del residual regional (2022) vs nacional (0.637)
    try:
        import geopandas as gpd
        from libpysal.weights import KNN
        from esda.moran import Moran
        g = gpd.read_parquet("data/raw/2026/modelo_2026r1/dim_territorio.parquet")
        g = g[g["nivel"] == "municipio"][["cod_reg", "geometry"]].rename(columns={"cod_reg": "cod_mpio"})
        rr = resid[2022].rename("res").reset_index().rename(columns={"index": "cod_mpio"})
        df = g.merge(rr, on="cod_mpio").dropna(subset=["res"])
        df = df[df.geometry.notna() & ~df.geometry.is_empty]
        pts = np.array([(p.x, p.y) for p in df.geometry.centroid])
        w = KNN.from_array(pts, k=8); w.transform = "r"
        Im = Moran(df["res"].values.astype(float), w, permutations=999)
        print(f"\n Moran's I residual REGIONAL (2022) = {Im.I:.3f} (p={Im.p_sim:.3f})  vs nacional 0.637")
        print(f"   {'↓ capturamos geografía' if Im.I < 0.637 else 'sin mejora'}")
    except Exception as ex:
        print("  (Moran no calculado:", ex, ")")

    # Pronóstico 2026 regional (banda por CV)
    from scipy.stats import t as tdist
    m26 = margenes(2026)
    pesos = {a: 0.5 if a in VIEJOS else 1.0 for a in TODOS}
    pred26 = pred_share_regional(m26, TODOS, reg, pesos)
    # los municipios sin región (OTRO) usan el promedio nacional regional como fallback omitido (peso ~0)
    masa = m26[["FIN_R", "FIN_L", "ELIM_R", "ELIM_C", "OTHERS"]].sum(axis=1)
    ok = pred26.notna()
    punto = float((pred26[ok] * masa[ok]).sum() / masa[ok].sum())
    n = len(cv); t95 = float(tdist.ppf(0.975, df=n-1))
    corr = punto - bias
    lo, hi = (corr - t95*s), (corr + t95*s)
    pwin = 1 - tdist.cdf((0.5 - corr) / s, df=n-1)
    print(f"\n=== PRONÓSTICO 2026 REGIONAL ===")
    print(f"punto {100*punto:.1f}%  corregido {100*corr:.1f}%")
    print(f"P(De la Espriella) = {100*pwin:.0f}%   IC95% t({n-1}) [{100*lo:.1f}%, {100*hi:.1f}%]")
    print(f"Lectura: {'EMPATE TÉCNICO' if .4<pwin<.6 else 'ventaja De la Espriella' if pwin>=.6 else 'ventaja Cepeda'}")


if __name__ == "__main__":
    main()
