#!/usr/bin/env python3
"""
FASE 4 · Preparación nivel PUESTO para calibración EI (robustez vs municipio)
=============================================================================
Construye matrices puesto×opción de R1 y R2 por balotaje, alineadas, con la MISMA
agrupación "Others" (<3% nacional) que a nivel municipio. Permite calibrar la EI con
~13.700 puestos (muchas más unidades → matriz mejor identificada) y comparar la matriz
resultante con la de municipio (chequeo de robustez / heterogeneidad intra-municipal).

Fuentes por año: 2022 CSV MMV, 2018 XLSX MMV, 2014 parquet (x_resum_puesto).
Clave de puesto: dep(2)+mun(3)+zona(3)+puesto(3).

Salida: data/interim/calib/puesto/balotaje_<anio>_R{1,2}_puesto.parquet
Uso: python -m src.calibracion.preparar_puesto --anio 2022
"""
from __future__ import annotations
import argparse, re, unicodedata
from pathlib import Path
import pandas as pd

OUT = Path("data/interim/calib/puesto")
RAW = Path("data/raw/historico")
UMBRAL = 0.03
ESPECIAL = re.compile(r"BLANCO|NULO|NO MARCAD|^Blancos$|^Nulos$|PROMOTOR", re.I)


def norm(s):
    if s is None or isinstance(s, float): return ""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return " ".join("".join(c if c.isalnum() else " " for c in s.upper()).split())


def especial_label(s):
    n = norm(s)
    if "BLANCO" in n or "PROMOTOR" in n: return "VOTO_BLANCO"
    if "NO MARCAD" in n: return "NO_MARCADO"
    if "NULO" in n: return "VOTO_NULO"
    return "ESPECIAL"


def _opcion_col(df):
    """Añade 'opcion' (candidato normalizado, OTHERS si <3% nacional, o etiqueta especial)."""
    df["es_esp"] = df["cand"].fillna("").str.contains(ESPECIAL)
    df["cand_norm"] = df["cand"].map(norm)
    reales = df[~df["es_esp"]]
    nat = reales.groupby("cand_norm")["votos"].sum()
    share = nat / nat.sum()
    agrupar = set(share[share < UMBRAL].index)
    def op(r):
        if r["es_esp"]: return especial_label(r["cand"])
        return "OTHERS" if r["cand_norm"] in agrupar else r["cand_norm"]
    df["opcion"] = df.apply(op, axis=1)
    return df


def _pivot(df):
    return df.pivot_table(index="cod_puesto", columns="opcion", values="votos",
                          aggfunc="sum", fill_value=0)


def carga_2022(ronda):
    f = RAW / f"2022_R{ronda}" / f"MMV_NACIONAL_PRESIDENTE_2022_{ronda}v.csv"
    d = pd.read_csv(f, sep=";", encoding="cp1252", dtype=str,
                    usecols=["DEP", "MUN", "ZONA", "PUESTO", "CANNOMBRE", "VOTOS"])
    d["votos"] = pd.to_numeric(d["VOTOS"], errors="coerce").fillna(0).astype(int)
    d["cod_puesto"] = (d["DEP"].str.zfill(2) + d["MUN"].str.zfill(3) +
                       d["ZONA"].str.zfill(3) + d["PUESTO"].str.zfill(3))
    d["cand"] = d["CANNOMBRE"]
    return d[["cod_puesto", "cand", "votos"]]


def carga_2018(ronda):
    import openpyxl
    f = RAW / f"2018_R{ronda}" / f"MMV_NACIONAL_PRESIDENTE_2018_{ronda}v.xlsx"
    sheet = "MMV ESCRUTINIO FINAL" if ronda == 1 else "MVV_Votación_Mesa_Mesa_2da Vuel"
    col_nom = "CANDIDATO"
    wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
    ws = wb[sheet]; it = ws.iter_rows(values_only=True)
    hdr = [str(h).strip() if h is not None else "" for h in next(it)]
    iD, iM, iZ = hdr.index("DEP"), hdr.index("MUN"), hdr.index("ZONA")
    iP = hdr.index("PSTO") if "PSTO" in hdr else hdr.index("PUESTO")
    iN, iV = hdr.index(col_nom), hdr.index("VOTOS")
    def comp(v, w):  # componente con ceros izq; puesto puede ser alfanumérico ('A1')
        s = str(v).strip()
        try: return f"{int(float(s)):0{w}d}"
        except (ValueError, TypeError): return s.zfill(w)
    acc = {}
    for r in it:
        if r[iD] is None: continue
        cp = comp(r[iD], 2) + comp(r[iM], 3) + comp(r[iZ], 3) + comp(r[iP], 3)
        key = (cp, str(r[iN]).strip())
        acc[key] = acc.get(key, 0) + int(r[iV] or 0)
    wb.close()
    return pd.DataFrame([{"cod_puesto": k[0], "cand": k[1], "votos": v} for k, v in acc.items()])


def carga_2014(ronda):
    f = Path("data/interim/historico") / f"2014_R{ronda}" / "fact_resultado_puesto.parquet"
    dc = pd.read_parquet(Path("data/interim/historico") / f"2014_R{ronda}" / "dim_candidato.parquet")
    d = pd.read_parquet(f).merge(dc[["codcan", "nombre"]], on="codcan", how="left")
    d = d.rename(columns={"cod_div": "cod_puesto", "nombre": "cand"})
    return d[["cod_puesto", "cand", "votos"]]


CARGA = {2014: carga_2014, 2018: carga_2018, 2022: carga_2022}


def construir(anio):
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    for ronda in (1, 2):
        d = CARGA[anio](ronda)
        d = _opcion_col(d)
        d = d.groupby(["cod_puesto", "opcion"], as_index=False)["votos"].sum()
        res[ronda] = _pivot(d)
    m1, m2 = res[1], res[2]
    comun = sorted(set(m1.index) & set(m2.index))
    a1, a2 = m1.loc[comun], m2.loc[comun]
    a1.to_parquet(OUT / f"balotaje_{anio}_R1_puesto.parquet")
    a2.to_parquet(OUT / f"balotaje_{anio}_R2_puesto.parquet")
    print(f"{anio} PUESTO: R1 puestos={len(m1)} R2={len(m2)} común={len(comun)} "
          f"soloR1={len(set(m1.index)-set(m2.index))} soloR2={len(set(m2.index)-set(m1.index))} "
          f"| R×C={a1.shape[1]}×{a2.shape[1]}")
    print(f"  ✔ -> {OUT}/balotaje_{anio}_R{{1,2}}_puesto.parquet")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anio", type=int, required=True, choices=[2014, 2018, 2022])
    construir(ap.parse_args().anio)


if __name__ == "__main__":
    main()
