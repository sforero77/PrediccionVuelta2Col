#!/usr/bin/env python3
"""Calibra EI por CLUSTER de perfil R1 (data-driven) para los 4 balotajes."""
from __future__ import annotations
import subprocess
from pathlib import Path
import pandas as pd
from src.transporte.transporte_relativo import margenes
from src.geografico.regiones import r2_blocs

RSCRIPT = r"C:\Program Files\R\R-4.6.0\bin\x64\Rscript.exe"
GEO = Path("data/interim/geografico"); BALOTAJES = [2010, 2014, 2018, 2022]


def main():
    cl = pd.read_parquet(GEO / "clusters_perfil.parquet")["cl"]
    for anio in BALOTAJES:
        d = GEO / str(anio)
        com = sorted(set(margenes(anio).index) & set(r2_blocs(anio).index))
        labs = [f"CL{int(cl.get(f'{anio}|{c}', -1))}" for c in com]
        pd.DataFrame({"region": labs}).to_csv(d / "cluster.csv", index=False)
        print(f"[{anio}] calibrando EI por cluster ({len(com)} municipios)...")
        r = subprocess.run([RSCRIPT, "src/geografico/ei_regiones.R", str(d/"r1.csv"),
                            str(d/"r2.csv"), str(d/"cluster.csv"), str(d/"cl"), "nslphom"],
                           capture_output=True, text=True, timeout=3000)
        print(r.stdout.strip() or r.stderr[-400:])
    print("✔ calibración por cluster lista")


if __name__ == "__main__":
    main()
