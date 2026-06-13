#!/usr/bin/env python3
"""
FASE 6 · MONTE CARLO — distribución del pronóstico 2026 (no un punto)
====================================================================
Propaga la incertidumbre del transporte a P(victoria) y a la banda de la cuota.
Fuentes de incertidumbre combinadas (ordenadas por magnitud, según lo medido):
  1. ANALOGÍA / fuente: la matriz de 2018 vs 2022 difiere (el backtest mostró que esto
     puede voltear ganadores). Se muestrea el continuo entre ambas + extrapolación moderada.
  2. ASIMETRÍA DERECHA: De la Espriella es outsider → más ruido en filas FIN_DER/ELIM_DER.
  3. Muestreo (bootstrap ~4pp) + método/nivel: ruido per-celda adicional.
  4. ENDOSO Paloma→De la Espriella (rúbrica): desplaza ELIM_DER→FIN_DER hacia ~0.85, con su
     propia incertidumbre (¿la maquinaria tradicional sigue al outsider?).
  5. TURNOUT diferencial 2026: desconocido → perturbación leve de la masa de eliminados.

OJO: el BLAS del env segfaulta → álgebra con einsum/elementwise, nunca matmul.

Uso: python -m src.transporte.montecarlo [--n 5000]
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from src.transporte.transporte import matriz_bloques, ROL_2026, ROW_ROLES, COL_ROLES

OUT = Path("data/interim/transporte")
FACTOP = Path("data/interim/prep/fact_opciones_municipio.parquet")
SEED = 20260608


def margenes_2026() -> pd.DataFrame:
    fo = pd.read_parquet(FACTOP)
    g = fo[fo["eleccion_id"] == "2026_R1"].copy()
    g["rol"] = g["opcion"].map(ROL_2026); g = g[g["rol"].notna()]
    piv = g.pivot_table(index="cod_mpio", columns="rol", values="votos", aggfunc="sum", fill_value=0)
    for r in ROW_ROLES:
        if r not in piv.columns:
            piv[r] = 0.0
    return piv[ROW_ROLES].astype(float)                   # muni × ROW (índice = cod_mpio)


def renorm_filas(M):
    M = np.clip(M, 0, None)
    return M / M.sum(axis=1, keepdims=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=5000)
    N = ap.parse_args().n
    rng = np.random.default_rng(SEED)

    B18 = matriz_bloques(2018).values            # ROW × COL
    B22 = matriz_bloques(2022).values
    Mbar = (B18 + B22) / 2
    iIZQ, iDER = COL_ROLES.index("FIN_IZQ"), COL_ROLES.index("FIN_DER")
    rDER, rELIMD = ROW_ROLES.index("FIN_DER"), ROW_ROLES.index("ELIM_DER")

    marg_df = margenes_2026()                     # muni × ROW (índice cod_mpio)
    marg = marg_df.values
    cods = marg_df.index.astype(str).to_numpy()
    masa = marg.sum(axis=0); masa_tot = masa.sum()

    # E4 · ruido per-celda: piso EDITORIAL (no estimado) que representa el error de muestreo/método
    # (~bootstrap 4pp) más una inflación DELIBERADA en las filas del outsider (De la Espriella) por la
    # mayor duda sobre su transferencia. La incertidumbre de ANALOGÍA (B18 vs B22) NO va aquí: la lleva
    # la mezcla convexa de abajo (a∈[-0.15,1.15]); antes se sumaba además `spread*0.6` → doble conteo.
    sd_base = np.full_like(Mbar, 0.04)
    sd_base[rDER, :] *= 1.8; sd_base[rELIMD, :] *= 1.8      # outsider: más incertidumbre (decisión de diseño)

    shares = np.empty(N)
    shares_muni = np.empty((N, marg.shape[0]))
    for s in range(N):
        # 1) analogía: convexa entre B18/B22 con extrapolación moderada
        a = rng.uniform(-0.15, 1.15)
        M = a * B18 + (1 - a) * B22
        # 2) ruido per-celda base (la analogía ya está en la mezcla convexa → sin `spread`, E4)
        M = M + rng.normal(0, sd_base)
        # 3) endoso Paloma→De la Espriella: ELIM_DER→FIN_DER hacia ~0.85 (con incertidumbre)
        objetivo = rng.normal(0.85, 0.10)
        peso = rng.uniform(0.3, 0.7)               # cuánto pesa el endoso vs histórico
        M[rELIMD, iDER] = (1 - peso) * M[rELIMD, iDER] + peso * objetivo
        M = renorm_filas(M)
        # 4) turnout: perturbar masa de eliminados ±15%
        m = marg.copy()
        m[:, [ROW_ROLES.index("ELIM_DER"), ROW_ROLES.index("ELIM_CEN"),
              ROW_ROLES.index("OTHERS")]] *= rng.uniform(0.85, 1.15)
        # aplicar (einsum, sin BLAS)
        pred = np.einsum("ij,jk->ik", m, M, optimize=False)
        pm_d = pred[:, iDER]; pm_i = pred[:, iIZQ]
        der = pm_d.sum(); izq = pm_i.sum()
        shares[s] = der / (der + izq)
        shares_muni[s] = pm_d / np.maximum(pm_d + pm_i, 1e-9)   # cuota por municipio en esta iteración

    p_der = float((shares > 0.5).mean())
    q = np.quantile(shares, [0.025, 0.05, 0.5, 0.95, 0.975]) * 100
    # BANDA POR MUNICIPIO: cuantiles de la distribución MC en cada municipio. La anchura refleja la
    # incertidumbre impulsada por la composición de 1ª vuelta (un municipio cargado en bloques inciertos
    # —eliminados de derecha, Fajardo, Others— sale más ancho). Correlacionada entre municipios por la
    # matriz común muestreada (es correcto: la duda dominante —qué matriz histórica aplica— golpea a todos).
    qm = np.quantile(shares_muni, [0.025, 0.5, 0.975], axis=0) * 100
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"cod_mpio": cods, "mc_lo": qm[0].round(1), "mc_med": qm[1].round(1),
                  "mc_hi": qm[2].round(1)}).to_parquet(OUT / "montecarlo_muni_2026.parquet", index=False)
    pd.DataFrame({"share_DER": shares}).to_parquet(OUT / "montecarlo_2026.parquet", index=False)
    print(f"=== MONTE CARLO 2026 (N={N}) ===")
    print(f"P(De la Espriella gana) = {100*p_der:.0f}%   |   P(Cepeda gana) = {100*(1-p_der):.0f}%")
    print(f"Cuota De la Espriella (válidos):  mediana {q[2]:.1f}%   "
          f"IC95% [{q[0]:.1f}%, {q[4]:.1f}%]   IC90% [{q[1]:.1f}%, {q[3]:.1f}%]")
    print(f"\nLectura: {'ventaja De la Espriella' if p_der>0.6 else 'EMPATE TÉCNICO' if p_der>0.4 else 'ventaja Cepeda'}"
          f" — la banda {'cruza' if q[0]<50<q[4] else 'NO cruza'} el 50%.")


if __name__ == "__main__":
    main()
