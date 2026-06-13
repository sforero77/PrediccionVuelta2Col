#!/usr/bin/env python3
"""
FASE 5/6 · TRANSPORTE RELATIVO (los 4 balotajes) + validación estadística (CV)
==============================================================================
Bloques RELATIVOS a los finalistas: FIN_R (finalista más a la derecha), FIN_L (más a la
izquierda), ELIM_R/C/L (eliminados por bloque), OTHERS, especiales. Así los 4 balotajes
aportan (2010/2014 fueron der-vs-centro; 2018/2022 izq-vs-der — todos informan FIN_R, ELIM_R, etc.).

TODO PURO ESTADÍSTICO: sin endosos de medios ni "inflación outsider" en el núcleo. La
incertidumbre sale de la DISPERSIÓN entre balotajes (cross-validation), no de juicios editoriales.

Salidas: CV (leave-one-out) transporte vs parsimonioso; Monte Carlo 2026 (banda estadística).
OJO BLAS: usar einsum, no matmul.

Uso: python -m src.transporte.transporte_relativo [--n 5000] [--peso_viejos 1.0]
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

CALIB = Path("data/interim/calib"); PREP = Path("data/interim/prep")
FACTOP = PREP / "fact_opciones_municipio.parquet"; OUT = Path("data/interim/transporte")
SEED = 20260608

# bloque de cada opción por balotaje (relativo): R1 (filas) y R2 (cols)
M = {
 2010:{"row":{"JUAN MANUEL SANTOS":"FIN_R","ANTANAS MOCKUS":"FIN_L","GERMAN VARGAS LLERAS":"ELIM_R",
              "NOEMI SANIN":"ELIM_R","RAFAEL PARDO":"ELIM_C","GUSTAVO PETRO":"ELIM_L","OTHERS":"OTHERS",
              "VOTO_BLANCO":"BLANCO","VOTO_NULO":"NULO","NO_MARCADO":"NO_MARCADO"},
       "col":{"JUAN MANUEL SANTOS":"FIN_R","ANTANAS MOCKUS":"FIN_L","VOTO_BLANCO":"BLANCO",
              "VOTO_NULO":"NULO","NO_MARCADO":"NO_MARCADO"}},
 2014:{"row":{"OSCAR IVAN ZULUAGA":"FIN_R","JUAN MANUEL SANTOS CALDERON":"FIN_L","MARTHA LUCIA RAMIREZ":"ELIM_R",
              "ENRIQUE PENALOSA":"ELIM_C","CLARA LOPEZ":"ELIM_L","VOTO_BLANCO":"BLANCO",
              "VOTO_NULO":"NULO","NO_MARCADO":"NO_MARCADO"},
       "col":{"OSCAR IVAN ZULUAGA":"FIN_R","JUAN MANUEL SANTOS CALDERON":"FIN_L","VOTO_BLANCO":"BLANCO",
              "VOTO_NULO":"NULO","NO_MARCADO":"NO_MARCADO"}},
 2018:{"row":{"IVAN DUQUE":"FIN_R","GUSTAVO PETRO":"FIN_L","GERMAN VARGAS LLERAS":"ELIM_R",
              "SERGIO FAJARDO":"ELIM_C","OTHERS":"OTHERS","VOTO_BLANCO":"BLANCO","VOTO_NULO":"NULO",
              "NO_MARCADO":"NO_MARCADO"},
       "col":{"DUQUE":"FIN_R","PETRO":"FIN_L","VOTO_BLANCO":"BLANCO","VOTO_NULO":"NULO","NO_MARCADO":"NO_MARCADO"}},
 2022:{"row":{"RODOLFO HERNANDEZ":"FIN_R","GUSTAVO PETRO":"FIN_L","FEDERICO GUTIERREZ":"ELIM_R",
              "SERGIO FAJARDO":"ELIM_C","OTHERS":"OTHERS","VOTO_BLANCO":"BLANCO","VOTO_NULO":"NULO",
              "NO_MARCADO":"NO_MARCADO"},
       "col":{"RODOLFO HERNANDEZ":"FIN_R","GUSTAVO PETRO":"FIN_L","VOTO_BLANCO":"BLANCO",
              "VOTO_NULO":"NULO","NO_MARCADO":"NO_MARCADO"}},
}
ROL_2026 = {"ABELARDO DE LA ESPRIELLA":"FIN_R","IVAN CEPEDA CASTRO":"FIN_L",
            "PALOMA VALENCIA LASERNA":"ELIM_R","SERGIO FAJARDO VALDERRAMA":"ELIM_C","OTHERS":"OTHERS"}
ROWS=["FIN_R","FIN_L","ELIM_R","ELIM_C","ELIM_L","OTHERS","BLANCO","NULO","NO_MARCADO"]
COLS=["FIN_R","FIN_L","BLANCO","NULO","NO_MARCADO"]
ANALOGOS=[2018,2022]; VIEJOS=[2010,2014]; TODOS=[2010,2014,2018,2022]


def mm(A,B): return np.einsum("ij,jk->ik",A.astype(float),B.astype(float),optimize=False)


def matriz_rel(anio):
    vv=pd.read_csv(CALIB/str(anio)/"ei_vtm_votos.csv",index_col=0)
    rmap,cmap=M[anio]["row"],M[anio]["col"]
    T=pd.DataFrame(0.0,index=ROWS,columns=COLS)
    for r in vv.index:
        rr=rmap.get(r)
        if rr is None: continue
        for c in vv.columns:
            cc=cmap.get(c)
            if cc is None: continue
            T.loc[rr,cc]+=vv.loc[r,c]
    return T.div(T.sum(axis=1).replace(0,1),axis=0)


def margenes(anio):
    fo=pd.read_parquet(FACTOP); g=fo[fo["eleccion_id"]==f"{anio}_R1"].copy()
    rmap = ROL_2026 if anio==2026 else {k:M[anio]["row"][k] for k in M[anio]["row"]}
    g["rol"]=g["opcion"].map(rmap); g=g[g["rol"].notna()]
    piv=g.pivot_table(index="cod_mpio",columns="rol",values="votos",aggfunc="sum",fill_value=0)
    for r in ROWS:
        if r not in piv.columns: piv[r]=0.0
    return piv[ROWS].astype(float)


def obs_share_R(anio):
    r2=pd.read_parquet(PREP/f"balotaje_{anio}_R2.parquet"); cmap=M[anio]["col"]
    R=[c for c in r2.columns if cmap.get(c)=="FIN_R"][0]; L=[c for c in r2.columns if cmap.get(c)=="FIN_L"][0]
    return r2[R]/(r2[R]+r2[L]), (r2[R]+r2[L])


def pred_share_R(margenes_df, matriz):
    pred=mm(margenes_df.values, matriz.values)
    pred=pd.DataFrame(pred,index=margenes_df.index,columns=COLS)
    return pred["FIN_R"]/(pred["FIN_R"]+pred["FIN_L"])


def parsimonioso_R(anio):
    r1=pd.read_parquet(PREP/f"balotaje_{anio}_R1.parquet"); rmap=M[anio]["row"]
    R=[c for c in r1.columns if rmap.get(c)=="FIN_R"][0]; L=[c for c in r1.columns if rmap.get(c)=="FIN_L"][0]
    return r1[R]/(r1[R]+r1[L])


def cv_backtest():
    print("=== CV leave-one-out (4 balotajes): transporte(media de los otros 3) vs parsimonioso ===")
    rows=[]
    for t in TODOS:
        obs,w=obs_share_R(t); w=(w/w.sum())
        fuentes=[a for a in TODOS if a!=t]
        Mt=sum(matriz_rel(a) for a in fuentes)/len(fuentes)
        tran=pred_share_R(margenes(t),Mt).reindex(obs.index)
        pars=parsimonioso_R(t).reindex(obs.index)
        nac=lambda s:float((s*w).sum())
        rows.append({"target":t,"nac_obs_R":round(100*nac(obs),1),
                     "nac_tran_R":round(100*nac(tran),1),"nac_pars_R":round(100*nac(pars),1),
                     "MAE_tran":round(float((tran-obs).abs().mul(w).sum()),4),
                     "MAE_pars":round(float((pars-obs).abs().mul(w).sum()),4),
                     "gana_tran":"R" if nac(tran)>.5 else "L","gana_pars":"R" if nac(pars)>.5 else "L",
                     "gana_real":"R" if nac(obs)>.5 else "L"})
    df=pd.DataFrame(rows); print(df.to_string(index=False))
    at=(df["gana_tran"]==df["gana_real"]).sum(); ap=(df["gana_pars"]==df["gana_real"]).sum()
    print(f"\n MAE medio: transporte={df['MAE_tran'].mean():.4f}  parsimonioso={df['MAE_pars'].mean():.4f}")
    print(f" ganador correcto: transporte {at}/4  parsimonioso {ap}/4")
    # error nacional out-of-sample (predicho - observado), en cuota
    df["err_tran"]=(df["nac_tran_R"]-df["nac_obs_R"])/100
    print(f" error nacional OOS transporte: media(sesgo)={df['err_tran'].mean():+.3f}  std={df['err_tran'].std(ddof=1):.3f}")
    return df


def montecarlo(n, peso_viejos):
    rng=np.random.default_rng(SEED)
    mats={a:matriz_rel(a).values for a in TODOS}
    pesos=np.array([peso_viejos if a in VIEJOS else 1.0 for a in TODOS]); pesos=pesos/pesos.sum()
    stack=np.stack([mats[a] for a in TODOS])                 # 4 × ROW × COL
    media=np.tensordot(pesos,stack,axes=(0,0)) if False else sum(pesos[i]*stack[i] for i in range(4))
    # sd entre balotajes por celda (dispersión estadística = incertidumbre del transporte)
    sd=np.sqrt(sum(pesos[i]*(stack[i]-media)**2 for i in range(4)))
    marg=margenes(2026).values; iR,iL=COLS.index("FIN_R"),COLS.index("FIN_L")
    elim=[ROWS.index(x) for x in ["ELIM_R","ELIM_C","ELIM_L","OTHERS"]]
    shares=np.empty(n)
    for s in range(n):
        T=media+rng.normal(0,sd)               # muestrea de la dispersión inter-balotaje
        T=np.clip(T,0,None)
        rs=T.sum(axis=1,keepdims=True)
        T=np.divide(T,rs,where=rs>0,out=np.zeros_like(T))     # filas vacías (p.ej. ELIM_L en 2026) → 0
        m=marg.copy(); m[:,elim]*=rng.uniform(0.9,1.1)        # turnout leve
        pred=mm(m,T); shares[s]=pred[:,iR].sum()/(pred[:,iR].sum()+pred[:,iL].sum())
    return shares


def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--n",type=int,default=20000)
    ap.add_argument("--peso_viejos",type=float,default=0.5)
    a=ap.parse_args(); OUT.mkdir(parents=True,exist_ok=True)
    cv=cv_backtest()
    sesgo=float(cv["err_tran"].mean()); s_oos=float(cv["err_tran"].std(ddof=1))

    # punto 2026 = transporte con la media de los 4 (relativo)
    pesos={a_:0.5 if a_ in VIEJOS else 1.0 for a_ in TODOS}; tot=sum(pesos.values())
    Mbar=sum((pesos[a_]/tot)*matriz_rel(a_) for a_ in TODOS)
    sh_pt=float(pred_share_R(margenes(2026),Mbar).pipe(lambda s:(s*1)).mean()) if False else None
    pr=mm(margenes(2026).values,Mbar.values)
    iR,iL=COLS.index("FIN_R"),COLS.index("FIN_L")
    punto=pr[:,iR].sum()/(pr[:,iR].sum()+pr[:,iL].sum())

    print(f"\n=== PRONÓSTICO 2026 — calibrado por CV (leave-one-out, PURO ESTADÍSTICO) ===")
    print(f"punto (transporte 4 balotajes): De la Espriella {100*punto:.1f}%")
    print(f"corrección de sesgo OOS: {100*sesgo:+.1f}pp  |  incertidumbre OOS (std): {100*s_oos:.1f}pp")
    rng=np.random.default_rng(SEED)
    sim=(punto-sesgo)+rng.normal(0,s_oos,a.n)         # intervalo de predicción calibrado por CV
    p=float((sim>.5).mean()); q=np.quantile(sim,[.025,.5,.975])*100
    pd.DataFrame({"share_R":sim}).to_parquet(OUT/"pronostico_2026_cv.parquet",index=False)
    print(f"\nP(De la Espriella gana) = {100*p:.0f}%   P(Cepeda gana) = {100*(1-p):.0f}%")
    print(f"Cuota De la Espriella: mediana {q[1]:.1f}%   IC95% [{q[0]:.1f}%, {q[2]:.1f}%]")
    lect = 'EMPATE TÉCNICO' if .4<p<.6 else ('ventaja De la Espriella' if p>=.6 else 'ventaja Cepeda')
    print(f"Lectura: {lect}; banda {'CRUZA' if q[0]<50<q[2] else 'NO cruza'} el 50%.")


if __name__=="__main__":
    main()
