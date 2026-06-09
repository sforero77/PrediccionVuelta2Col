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


def margenes_2026() -> np.ndarray:
    fo = pd.read_parquet(FACTOP)
    g = fo[fo["eleccion_id"] == "2026_R1"].copy()
    g["rol"] = g["opcion"].map(ROL_2026); g = g[g["rol"].notna()]
    piv = g.pivot_table(index="cod_mpio", columns="rol", values="votos", aggfunc="sum", fill_value=0)
    for r in ROW_ROLES:
        if r not in piv.columns:
            piv[r] = 0.0
    return piv[ROW_ROLES].astype(float).values            # muni × ROW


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
    spread = np.abs(B18 - B22)                    # dispersión de analogía (proxy de sd)
    iIZQ, iDER = COL_ROLES.index("FIN_IZQ"), COL_ROLES.index("FIN_DER")
    rDER, rELIMD = ROW_ROLES.index("FIN_DER"), ROW_ROLES.index("ELIM_DER")

    marg = margenes_2026()                        # muni × ROW
    masa = marg.sum(axis=0); masa_tot = masa.sum()

    # ruido per-celda base (bootstrap ~4pp) + inflación asimétrica derecha
    sd_base = np.full_like(Mbar, 0.04)
    sd_base[rDER, :] *= 1.8; sd_base[rELIMD, :] *= 1.8      # outsider: más incertidumbre

    shares = np.empty(N)
    for s in range(N):
        # 1) analogía: convexa entre B18/B22 con extrapolación moderada
        a = rng.uniform(-0.15, 1.15)
        M = a * B18 + (1 - a) * B22
        # 2) ruido per-celda (analogía-spread + base)
        M = M + rng.normal(0, spread * 0.6 + sd_base)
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
        der = pred[:, iDER].sum(); izq = pred[:, iIZQ].sum()
        shares[s] = der / (der + izq)

    p_der = float((shares > 0.5).mean())
    q = np.quantile(shares, [0.025, 0.05, 0.5, 0.95, 0.975]) * 100
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"share_DER": shares}).to_parquet(OUT / "montecarlo_2026.parquet", index=False)
    print(f"=== MONTE CARLO 2026 (N={N}) ===")
    print(f"P(De la Espriella gana) = {100*p_der:.0f}%   |   P(Cepeda gana) = {100*(1-p_der):.0f}%")
    print(f"Cuota De la Espriella (válidos):  mediana {q[2]:.1f}%   "
          f"IC95% [{q[0]:.1f}%, {q[4]:.1f}%]   IC90% [{q[1]:.1f}%, {q[3]:.1f}%]")
    print(f"\nLectura: {'ventaja De la Espriella' if p_der>0.6 else 'EMPATE TÉCNICO' if p_der>0.4 else 'ventaja Cepeda'}"
          f" — la banda {'cruza' if q[0]<50<q[4] else 'NO cruza'} el 50%.")


if __name__ == "__main__":
    main()
