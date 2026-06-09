#!/usr/bin/env python3
"""
FASE 4 · Calibración EI — wrapper Python → Rscript(nslphom) con validación crítica
==================================================================================
Para cada balotaje (2010/2014/2018/2022) estima la matriz de transferencia R1→R2 por
inferencia ecológica (nslphom) y la VALIDA:
  - bondad de ajuste interna (márgenes R2 reconstruidos = observados)
  - chequeo de celdas extremas (proporción de 0/1; nslphom corrige el sesgo extremo)
  - heterogeneidad HETe reportada por elección
  - sanidad interpretativa (lealtad de finalistas; impresión de la matriz)

Salida: data/interim/calib/vtm_<anio>.parquet  +  diagnósticos
Uso: python -m src.calibracion.calibrar [--anio 2018]   (sin --anio = los 4 balotajes)
"""
from __future__ import annotations
import argparse
import subprocess
from pathlib import Path
import pandas as pd

RSCRIPT = r"C:\Program Files\R\R-4.6.0\bin\x64\Rscript.exe"
RSCRIPT_EI = "src/calibracion/ei_nslphom.R"
PREP = Path("data/interim/prep")
OUT = Path("data/interim/calib")
BALOTAJES = [2010, 2014, 2018, 2022]


def calibrar(anio: int) -> dict:
    d = OUT / str(anio); d.mkdir(parents=True, exist_ok=True)
    r1 = pd.read_parquet(PREP / f"balotaje_{anio}_R1.parquet")
    r2 = pd.read_parquet(PREP / f"balotaje_{anio}_R2.parquet")
    r1.reset_index(drop=True).to_csv(d / "r1.csv", index=False)
    r2.reset_index(drop=True).to_csv(d / "r2.csv", index=False)

    pref = str(d / "ei")
    res = subprocess.run([RSCRIPT, RSCRIPT_EI, str(d / "r1.csv"), str(d / "r2.csv"), pref],
                         capture_output=True, text=True, timeout=600)
    if res.returncode != 0:
        raise RuntimeError(f"{anio}: nslphom falló:\n{res.stderr[-800:]}")

    vtm = pd.read_csv(f"{pref}_vtm.csv", index_col=0)
    diag = pd.read_csv(f"{pref}_diag.csv").iloc[0].to_dict()
    rec = pd.read_csv(f"{pref}_r2_recuperado.csv")
    vtm.to_parquet(OUT / f"vtm_{anio}.parquet")

    # --- validaciones ---
    err_max = float(rec["dif_rel_pct"].abs().max())            # bondad de ajuste
    cells = vtm.values / 100.0
    frac_extremas = float(((cells <= 0.0001) | (cells >= 0.9999)).mean())   # 0/1
    het = float(diag["HETe"])
    return {"anio": anio, "n_unidades": int(diag["n_unidades"]),
            "R": int(diag["R"]), "C": int(diag["C"]), "HETe": het,
            "ajuste_err_max_pct": round(err_max, 4),
            "frac_celdas_extremas": round(frac_extremas, 3),
            "vtm": vtm}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anio", type=int, choices=BALOTAJES)
    args = ap.parse_args()
    anios = [args.anio] if args.anio else BALOTAJES

    resumen = []
    for a in anios:
        print(f"\n{'='*60}\nCalibrando {a} (nslphom)...\n{'='*60}")
        r = calibrar(a)
        print(f"  unidades={r['n_unidades']} R×C={r['R']}×{r['C']} HETe={r['HETe']} "
              f"| ajuste err máx={r['ajuste_err_max_pct']}% | celdas 0/1={r['frac_celdas_extremas']*100:.1f}%")
        print(r["vtm"].round(1).to_string())
        resumen.append({k: v for k, v in r.items() if k != "vtm"})

    rep = pd.DataFrame(resumen)
    print(f"\n{'='*60}\nRESUMEN CALIBRACIÓN\n{'='*60}")
    print(rep.to_string(index=False))
    print("\n[validación]")
    print(f" - bondad de ajuste (márgenes R2 recuperados): err máx {rep['ajuste_err_max_pct'].max()}% "
          f"-> {'OK (<0.5%)' if rep['ajuste_err_max_pct'].max() < 0.5 else 'REVISAR'}")
    print(f" - celdas extremas 0/1: máx {rep['frac_celdas_extremas'].max()*100:.1f}% "
          f"(nslphom corrige el sesgo extremo)")
    print(f" - heterogeneidad HETe por año: {dict(zip(rep['anio'], rep['HETe']))}")
    rep.to_csv(OUT / "resumen_calibracion.csv", index=False)
    print(f"✔ -> {OUT}/vtm_<anio>.parquet + resumen_calibracion.csv")


if __name__ == "__main__":
    main()
