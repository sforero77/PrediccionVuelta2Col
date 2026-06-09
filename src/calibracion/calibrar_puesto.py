#!/usr/bin/env python3
"""
FASE 4 · Calibración a nivel PUESTO (por bloques depto) y comparación con municipio
===================================================================================
Robustez de la matriz de transferencia ante el nivel de agregación:
  - municipio (nslphom nacional, ya calibrado)
  - municipio (tslphom nacional) — control del MÉTODO
  - puesto (tslphom por bloques de departamento → nacional) — efecto del NIVEL

Si las tres matrices coinciden → el resultado es robusto al nivel de agregación.

Uso: python -m src.calibracion.calibrar_puesto --anio 2022
"""
from __future__ import annotations
import argparse, subprocess
from pathlib import Path
import pandas as pd

RSCRIPT = r"C:\Program Files\R\R-4.6.0\bin\x64\Rscript.exe"
PUESTO = Path("data/interim/calib/puesto")
CALIB = Path("data/interim/calib")
PREP = Path("data/interim/prep")


def _run(rscript, *args, timeout=1200):
    r = subprocess.run([RSCRIPT, rscript, *map(str, args)],
                       capture_output=True, text=True, timeout=timeout)
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--anio", type=int, required=True)
    anio = ap.parse_args().anio
    d = PUESTO / str(anio); d.mkdir(parents=True, exist_ok=True)

    # --- matrices puesto (comunes R1∩R2) + vector de depto ---
    a1 = pd.read_parquet(PUESTO / f"balotaje_{anio}_R1_puesto.parquet")
    a2 = pd.read_parquet(PUESTO / f"balotaje_{anio}_R2_puesto.parquet")
    a1.reset_index(drop=True).to_csv(d / "r1.csv", index=False)
    a2.reset_index(drop=True).to_csv(d / "r2.csv", index=False)
    pd.DataFrame({"dep": [p[:2] for p in a1.index]}).to_csv(d / "dep.csv", index=False)

    # --- puesto por bloques (tslphom) ---
    print(f"[{anio}] calibrando PUESTO por bloques de departamento (tslphom)...")
    r = _run("src/calibracion/ei_puesto_bloques.R", d/"r1.csv", d/"r2.csv", d/"dep.csv",
             str(d/"bloques"), "tslphom", timeout=2400)
    print("  " + (r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]))

    # --- municipio tslphom (control de método) ---
    m1 = PREP / f"balotaje_{anio}_R1.parquet"; m2 = PREP / f"balotaje_{anio}_R2.parquet"
    pd.read_parquet(m1).reset_index(drop=True).to_csv(d/"mun_r1.csv", index=False)
    pd.read_parquet(m2).reset_index(drop=True).to_csv(d/"mun_r2.csv", index=False)
    print(f"[{anio}] calibrando MUNICIPIO con tslphom (control de método)...")
    _run("src/calibracion/ei_nslphom.R", d/"mun_r1.csv", d/"mun_r2.csv", str(d/"mun_tslphom"), "tslphom")

    # --- comparación de las tres matrices ---
    mun_ns = pd.read_parquet(CALIB / f"vtm_{anio}.parquet")
    mun_ts = pd.read_csv(f"{d}/mun_tslphom_vtm.csv", index_col=0)
    pue = pd.read_csv(f"{d}/bloques_vtm.csv", index_col=0)
    filas = [f for f in mun_ns.index if f in pue.index and f in mun_ts.index]
    cols = [c for c in mun_ns.columns if c in pue.columns and c in mun_ts.columns]

    def dif(a, b): return (a.loc[filas, cols] - b.loc[filas, cols]).abs().values
    print(f"\n=== Comparación de matrices {anio} (pp) ===")
    print("MUNICIPIO nslphom:"); print(mun_ns.loc[filas, cols].round(1).to_string())
    print("\nPUESTO (bloques tslphom):"); print(pue.loc[filas, cols].round(1).to_string())
    d_metodo = dif(mun_ns, mun_ts)
    d_nivel = dif(mun_ns, pue)
    print(f"\n[robustez]")
    print(f" - efecto MÉTODO (muni nslphom vs muni tslphom): dif media={d_metodo.mean():.2f}pp máx={d_metodo.max():.2f}pp")
    print(f" - efecto NIVEL  (muni nslphom vs puesto bloques): dif media={d_nivel.mean():.2f}pp máx={d_nivel.max():.2f}pp")


if __name__ == "__main__":
    main()
