#!/usr/bin/env python3
"""
FASE 3 · Paso 4 — Alinear márgenes R1↔R2 por municipio (insumo EI)
==================================================================
Por cada balotaje (2010/2014/2018/2022) produce las matrices municipio × opción de R1 y R2
sobre el MISMO conjunto de municipios, y cuantifica el cambio de turnout entre rondas
(entradas/salidas netas, Romero et al. 2020), que `nslphom` absorbe vía new_and_exit_voters.

Salida (para Fase 4):
  data/interim/prep/balotaje_<anio>_R1.parquet  (municipio × opción, votos R1)
  data/interim/prep/balotaje_<anio>_R2.parquet  (municipio × opción, votos R2)
  data/interim/prep/alineacion_validacion.md

Uso: python -m src.prep.alinear_margenes
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

OUT = Path("data/interim/prep")
FACT = OUT / "fact_opciones_municipio.parquet"


def matriz(df, anio, ronda):
    g = df[(df["anio"] == anio) & (df["ronda"] == ronda)]
    return g.pivot_table(index="cod_mpio", columns="opcion", values="votos",
                         aggfunc="sum", fill_value=0)


def main():
    df = pd.read_parquet(FACT)
    balotajes = sorted(df[df["ronda"] == 2]["anio"].unique())
    lineas = []
    print("=== Alineación R1↔R2 por balotaje ===")
    for anio in balotajes:
        m1, m2 = matriz(df, anio, 1), matriz(df, anio, 2)
        s1, s2 = set(m1.index), set(m2.index)
        comun = sorted(s1 & s2)
        solo1, solo2 = sorted(s1 - s2), sorted(s2 - s1)

        # alinear al conjunto común
        a1, a2 = m1.loc[comun], m2.loc[comun]
        a1.to_parquet(OUT / f"balotaje_{anio}_R1.parquet")
        a2.to_parquet(OUT / f"balotaje_{anio}_R2.parquet")

        # turnout (sufragantes = suma de TODAS las opciones, incl. blanco/nulo)
        v1, v2 = a1.sum(axis=1), a2.sum(axis=1)
        neto = (v2 - v1)
        ent = neto[neto > 0].sum(); sal = -neto[neto < 0].sum()
        tot1 = v1.sum()
        # municipios donde el cambio de turnout supera 30% (chequeo de anomalías)
        cambio_rel = (neto.abs() / v1.replace(0, 1))
        anom = int((cambio_rel > 0.30).sum())

        print(f"\n {anio}: R1 muni={len(s1)} R2 muni={len(s2)} común={len(comun)} "
              f"soloR1={len(solo1)} soloR2={len(solo2)}")
        print(f"        R={a1.shape[1]} opciones R1, C={a2.shape[1]} opciones R2")
        print(f"        turnout R1={int(tot1):,} R2={int(v2.sum()):,} | "
              f"entradas netas={int(ent):,} ({100*ent/tot1:.1f}%) salidas={int(sal):,} "
              f"({100*sal/tot1:.1f}%) | muni con |Δturnout|>30%: {anom}")
        lineas.append(
            f"- **{anio}:** común={len(comun)} (soloR1={solo1[:5]}, soloR2={solo2[:5]}); "
            f"R×C = {a1.shape[1]}×{a2.shape[1]}; Δturnout neto "
            f"+{100*ent/tot1:.1f}%/-{100*sal/tot1:.1f}%; anómalos(>30%)={anom}")

        # --- VALIDACIÓN por balotaje ---
        assert len(comun) >= 0.98 * max(len(s1), len(s2)), \
            f"{anio}: demasiados municipios sin pareja R1/R2"

    print("\n[validación] todos los balotajes: ≥98% de municipios con pareja R1↔R2 ✓")
    with open(OUT / "alineacion_validacion.md", "w", encoding="utf-8") as f:
        f.write("# Fase 3 · Paso 4 — Alineación de márgenes R1↔R2\n\n")
        f.write("\n".join(lineas) + "\n")
    print(f"✔ -> matrices balotaje_<anio>_R{{1,2}}.parquet + alineacion_validacion.md")


if __name__ == "__main__":
    main()
