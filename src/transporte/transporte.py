#!/usr/bin/env python3
"""
FASE 4d/e · TRANSPORTE a 2026 — matriz de bloques (izq/centro/der) → pronóstico
================================================================================
NO es inferencia ecológica: es "matriz asumida × R1 observado" (Anexo A §1).
Construye una matriz de transferencia por BLOQUES desde los balotajes ANÁLOGOS a 2026
(2018 y 2022, ambos izquierda-vs-derecha; 2010/2014 fueron centro-vs-derecha → menos análogos),
y la aplica al R1 2026 por municipio para predecir el R2 Cepeda vs De la Espriella.

Endosos (rúbrica `config/bloques_endosos.yaml`) entran como ajuste a priori (espíritu lp_apriori).

Salida: data/interim/transporte/pred_2026_municipio.parquet + matriz_bloques.csv
Uso: python -m src.transporte.transporte
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd

CALIB = Path("data/interim/calib")
OUT = Path("data/interim/transporte")
FACTOP = Path("data/interim/prep/fact_opciones_municipio.parquet")

# --- mapeo de opción → ROL de bloque, por balotaje (de config/bloques_endosos.yaml) ---
ROLES = {
    2018: {"row": {"IVAN DUQUE": "FIN_DER", "GUSTAVO PETRO": "FIN_IZQ",
                   "GERMAN VARGAS LLERAS": "ELIM_DER", "SERGIO FAJARDO": "ELIM_CEN",
                   "OTHERS": "OTHERS", "VOTO_BLANCO": "BLANCO", "VOTO_NULO": "NULO",
                   "NO_MARCADO": "NO_MARCADO"},
           "col": {"DUQUE": "FIN_DER", "PETRO": "FIN_IZQ", "VOTO_BLANCO": "BLANCO",
                   "VOTO_NULO": "NULO", "NO_MARCADO": "NO_MARCADO"}},
    2022: {"row": {"GUSTAVO PETRO": "FIN_IZQ", "RODOLFO HERNANDEZ": "FIN_DER",
                   "FEDERICO GUTIERREZ": "ELIM_DER", "SERGIO FAJARDO": "ELIM_CEN",
                   "OTHERS": "OTHERS", "VOTO_BLANCO": "BLANCO", "VOTO_NULO": "NULO",
                   "NO_MARCADO": "NO_MARCADO"},
           "col": {"GUSTAVO PETRO": "FIN_IZQ", "RODOLFO HERNANDEZ": "FIN_DER",
                   "VOTO_BLANCO": "BLANCO", "VOTO_NULO": "NULO", "NO_MARCADO": "NO_MARCADO"}},
}
# 2026 R1: opción → rol
ROL_2026 = {"ABELARDO DE LA ESPRIELLA": "FIN_DER", "IVAN CEPEDA CASTRO": "FIN_IZQ",
            "PALOMA VALENCIA LASERNA": "ELIM_DER", "SERGIO FAJARDO VALDERRAMA": "ELIM_CEN",
            "OTHERS": "OTHERS"}

ROW_ROLES = ["FIN_IZQ", "FIN_DER", "ELIM_DER", "ELIM_CEN", "OTHERS", "BLANCO", "NULO", "NO_MARCADO"]
COL_ROLES = ["FIN_IZQ", "FIN_DER", "BLANCO", "NULO", "NO_MARCADO"]


def matriz_bloques(anio: int) -> pd.DataFrame:
    """Agrega la VTM en votos a roles de bloque y devuelve proporciones (fila)."""
    vv = pd.read_csv(CALIB / str(anio) / "ei_vtm_votos.csv", index_col=0)
    rmap, cmap = ROLES[anio]["row"], ROLES[anio]["col"]
    M = pd.DataFrame(0.0, index=ROW_ROLES, columns=COL_ROLES)
    for r in vv.index:
        rr = rmap.get(r)
        if rr is None:
            continue                      # NET_ENTRIES u opción no mapeada → fuera
        for c in vv.columns:
            cc = cmap.get(c)
            if cc is None:
                continue                  # NET_EXITS → fuera (predicción sobre votantes R1)
            M.loc[rr, cc] += vv.loc[r, c]
    return M.div(M.sum(axis=1).replace(0, 1), axis=0)   # proporciones por fila


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # --- matriz de bloques promedio de los análogos (2018, 2022) ---
    B18, B22 = matriz_bloques(2018), matriz_bloques(2022)
    base = (B18 + B22) / 2
    base.to_csv(OUT / "matriz_bloques.csv")
    print("=== Matriz de transferencia por BLOQUES (promedio 2018+2022, %) ===")
    print((base * 100).round(1).to_string())

    # --- 2026 R1 por municipio × rol ---
    fo = pd.read_parquet(FACTOP)
    g = fo[fo["eleccion_id"] == "2026_R1"].copy()
    g["rol"] = g["opcion"].map(ROL_2026)
    g = g[g["rol"].notna()]                  # descartar opciones no mapeadas (evita columna NaN)
    piv = g.pivot_table(index="cod_mpio", columns="rol", values="votos", aggfunc="sum", fill_value=0)
    for r in ROW_ROLES:
        if r not in piv.columns:
            piv[r] = 0.0
    piv = piv[ROW_ROLES].astype(float)

    # --- aplicar matriz: R1(roles) × matriz → R2(finalistas) por municipio ---
    # OJO: el BLAS de este entorno segfaulta en np.matmul/dot → usar einsum(optimize=False).
    pred = np.einsum("ij,jk->ik", piv.values.astype(float), base.values.astype(float),
                     optimize=False)        # muni×ROW @ ROW×COL, sin BLAS
    pred = pd.DataFrame(pred, index=piv.index, columns=COL_ROLES)
    pred["pred_DER"] = pred["FIN_DER"]; pred["pred_IZQ"] = pred["FIN_IZQ"]
    pred["share_DER"] = pred["pred_DER"] / (pred["pred_DER"] + pred["pred_IZQ"])  # válidos: 2 finalistas
    pred.to_parquet(OUT / "pred_2026_municipio.parquet")

    # --- nacional ---
    tot_der = pred["pred_DER"].sum(); tot_izq = pred["pred_IZQ"].sum()
    share_der_nac = tot_der / (tot_der + tot_izq)
    print(f"\n=== PRONÓSTICO 2026 (punto, sin incertidumbre aún) ===")
    print(f"De la Espriella (DER): {100*share_der_nac:.1f}%  |  Cepeda (IZQ): {100*(1-share_der_nac):.1f}%")
    print(f"Ganador (punto): {'DE LA ESPRIELLA' if share_der_nac>0.5 else 'CEPEDA'}")
    print(f"municipios donde gana DER: {(pred['share_DER']>0.5).sum()}/{len(pred)}")
    print("\n[nota] punto sin endosos a priori ni turnout ni banda — esos van en el Monte Carlo.")


if __name__ == "__main__":
    main()
