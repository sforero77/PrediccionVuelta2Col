#!/usr/bin/env python3
"""Calibra EI por región para los 4 balotajes (insumo del modelo regional)."""
from __future__ import annotations
import subprocess
from pathlib import Path
import pandas as pd
from src.transporte.transporte_relativo import margenes
from src.geografico.regiones import r2_blocs, region_de_municipio

RSCRIPT = r"C:\Program Files\R\R-4.6.0\bin\x64\Rscript.exe"
OUT = Path("data/interim/geografico")
BALOTAJES = [2010, 2014, 2018, 2022]


def main():
    reg = region_de_municipio()
    for anio in BALOTAJES:
        d = OUT / str(anio); d.mkdir(parents=True, exist_ok=True)
        r1 = margenes(anio); r2 = r2_blocs(anio)
        com = sorted(set(r1.index) & set(r2.index))
        r1, r2 = r1.loc[com], r2.loc[com]
        r1.reset_index(drop=True).to_csv(d / "r1.csv", index=False)
        r2.reset_index(drop=True).to_csv(d / "r2.csv", index=False)
        pd.DataFrame({"region": reg.reindex(com).fillna("OTRO").values}).to_csv(d / "region.csv", index=False)
        print(f"[{anio}] calibrando EI por región ({len(com)} municipios)...")
        res = subprocess.run([RSCRIPT, "src/geografico/ei_regiones.R",
                              str(d/"r1.csv"), str(d/"r2.csv"), str(d/"region.csv"),
                              str(d/"reg"), "nslphom"], capture_output=True, text=True, timeout=3000)
        print(res.stdout.strip() or res.stderr[-500:])
    print("✔ calibración regional lista")


if __name__ == "__main__":
    main()
