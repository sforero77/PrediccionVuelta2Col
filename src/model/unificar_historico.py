#!/usr/bin/env python3
"""
UNIFICADOR histórico — un solo formato largo a nivel MUNICIPIO
=============================================================
Lee las distintas fuentes presidenciales (cada año en formato/codificación
propia) y las normaliza al MISMO esquema estrella largo, agregando de mesa a
municipio. Salida única que el resto del pipeline consume sin saber el origen.

Esquema unificado (1 fila por elección x municipio x candidato):
    eleccion_id, anio, ronda, nivel,
    cod_dep, cod_mun, cod_mpio,        # DIVIPOL Registraduría (string, ceros izq). NO DANE.
    dep_nombre, mun_nombre,
    codcan, candidato, codpar, partido,
    votos

Fuentes y adaptadores:
    2022 R1/R2 -> CSV cp1252 ';'  (nombres inline)
    2018 R1    -> XLSX hoja 'MMV ESCRUTINIO FINAL' + hoja 'DIVIPOL' (nombres/censo)
    2018 R2    -> XLSX hoja única; nombres desde la hoja DIVIPOL del archivo de R1
    (2014 ya está extraído por estadisticas_sqlite.py; se integra aparte.)

CONVENCIONES: códigos string con ceros a la izquierda; CSV en cp1252; el "mojibake"
de consola es solo display (correr con PYTHONUTF8=1). Códigos DIVIPOL (≠ DANE):
el crosswalk a DANE es de Fase 3.

Uso:
    python -m src.model.unificar_historico                 # procesa 2018 y 2022
    python -m src.model.unificar_historico --solo 2022_R1  # una sola elección
"""
from __future__ import annotations
import argparse
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/historico")
OUT = Path("data/interim/unificado")

UNIFIED_COLS = ["eleccion_id", "anio", "ronda", "nivel", "cod_dep", "cod_mun",
                "cod_mpio", "dep_nombre", "mun_nombre", "codcan", "candidato",
                "codpar", "partido", "votos"]


def _pad(dep, mun) -> tuple[str, str, str]:
    d = f"{int(dep):02d}"
    m = f"{int(mun):03d}"
    return d, m, d + m


def _finalize(df: pd.DataFrame, eleccion_id: str, anio: int, ronda: int) -> pd.DataFrame:
    """Asegura columnas, tipos y orden del esquema unificado."""
    df = df.copy()
    df["eleccion_id"] = eleccion_id
    df["anio"] = anio
    df["ronda"] = ronda
    df["nivel"] = "municipio"
    for c in ["candidato", "dep_nombre", "mun_nombre", "partido"]:
        if c in df:
            df[c] = df[c].astype(str).str.strip()
    df["votos"] = df["votos"].fillna(0).astype(int)
    for c in UNIFIED_COLS:
        if c not in df:
            df[c] = None
    return df[UNIFIED_COLS]


# ------------------------------------------------------------------ ADAPTADOR CSV 2022
def adapt_csv_2022(path: Path, eleccion_id: str, anio: int, ronda: int) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", encoding="cp1252", dtype=str,
                     usecols=["DEP", "DEPNOMBRE", "MUN", "MUNNOMBRE",
                              "PAR", "PARNOMBRE", "CAN", "CANNOMBRE", "VOTOS"])
    df["votos"] = pd.to_numeric(df["VOTOS"], errors="coerce").fillna(0).astype(int)
    g = (df.groupby(["DEP", "MUN", "CAN"], as_index=False)
           .agg(votos=("votos", "sum"),
                dep_nombre=("DEPNOMBRE", "first"), mun_nombre=("MUNNOMBRE", "first"),
                candidato=("CANNOMBRE", "first"),
                codpar=("PAR", "first"), partido=("PARNOMBRE", "first")))
    cods = g.apply(lambda r: _pad(r["DEP"], r["MUN"]), axis=1, result_type="expand")
    g[["cod_dep", "cod_mun", "cod_mpio"]] = cods
    g = g.rename(columns={"CAN": "codcan"})
    g["codcan"] = g["codcan"].astype(str).str.lstrip("0").replace("", "0")
    return _finalize(g, eleccion_id, anio, ronda)


# ------------------------------------------------------------------ ADAPTADOR XLSX 2018
def _divipol_2018(xlsx_r1: Path) -> dict[tuple[str, str], tuple[str, str]]:
    """(cod_dep,cod_mun) -> (dep_nombre, mun_nombre) desde la hoja DIVIPOL de 2018 R1."""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx_r1, read_only=True, data_only=True)
    ws = wb["DIVIPOL"]
    it = ws.iter_rows(values_only=True)
    header = [str(h).strip() if h is not None else "" for h in next(it)]
    iDEP, iMUN = header.index("DEP"), header.index("MUN")
    iDN, iMN = header.index("DEPARTAMENTO"), header.index("MUNICIPIO")
    out: dict[tuple[str, str], tuple[str, str]] = {}
    for r in it:
        if r[iDEP] is None:
            continue
        d, m, _ = _pad(r[iDEP], r[iMUN])
        out.setdefault((d, m), (str(r[iDN]).strip(), str(r[iMN]).strip()))
    wb.close()
    return out


def adapt_xlsx_2018(xlsx: Path, sheet: str, col_codcan: str, eleccion_id: str,
                    anio: int, ronda: int, divipol: dict) -> pd.DataFrame:
    """Agrega mesa->municipio en streaming (read_only) para no cargar 88 MB en RAM."""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    ws = wb[sheet]
    it = ws.iter_rows(values_only=True)
    header = [str(h).strip() if h is not None else "" for h in next(it)]
    iDEP, iMUN = header.index("DEP"), header.index("MUN")
    iCAN = header.index(col_codcan)
    iNOM = header.index("CANDIDATO")
    iPAR = header.index("PAR")
    iVOT = header.index("VOTOS")
    iPARN = header.index("PARTIDO") if "PARTIDO" in header else None

    acc: dict[tuple, list] = {}   # (cod_dep,cod_mun,codcan) -> [votos, nombre, codpar, partido]
    for r in it:
        if r[iDEP] is None:
            continue
        d, m, _ = _pad(r[iDEP], r[iMUN])
        codcan = str(r[iCAN]).strip()
        key = (d, m, codcan)
        v = int(r[iVOT] or 0)
        if key in acc:
            acc[key][0] += v
        else:
            acc[key] = [v, str(r[iNOM]).strip(), str(r[iPAR]).strip(),
                        str(r[iPARN]).strip() if iPARN is not None else None]
    wb.close()

    rows = []
    for (d, m, codcan), (votos, nombre, codpar, partido) in acc.items():
        dn, mn = divipol.get((d, m), (None, None))
        rows.append({"cod_dep": d, "cod_mun": m, "cod_mpio": d + m,
                     "dep_nombre": dn, "mun_nombre": mn, "codcan": codcan,
                     "candidato": nombre, "codpar": codpar, "partido": partido,
                     "votos": votos})
    return _finalize(pd.DataFrame(rows), eleccion_id, anio, ronda)


# ------------------------------------------------------------------ ADAPTADOR PARQUET 2014
def adapt_parquet_2014(eleccion_id: str, anio: int, ronda: int, divipol: dict) -> pd.DataFrame:
    """Pliega lo ya extraído por estadisticas_sqlite.py (2014) al formato unificado.

    2014 comparte el código DIVIPOL (cod_div = depto2+mpio3) con 2018/2022, así que el
    nombre de municipio se reusa del mapeo DIVIPOL 2018 (mismos códigos)."""
    base = Path("data/interim/historico") / eleccion_id
    fact = pd.read_parquet(base / "fact_resultado_municipio.parquet")
    dimc = pd.read_parquet(base / "dim_candidato.parquet")[["codcan", "nombre", "desc_partido"]]
    df = fact.merge(dimc, on="codcan", how="left")
    df["cod_mpio"] = df["cod_div"].astype(str)
    df["cod_dep"] = df["cod_div_dpto"].astype(str)
    df["cod_mun"] = df["cod_mpio"].str[2:]
    nombres = df.apply(lambda r: divipol.get((r["cod_dep"], r["cod_mun"]), (None, None)),
                       axis=1, result_type="expand")
    df["dep_nombre"], df["mun_nombre"] = nombres[0], nombres[1]
    df = df.rename(columns={"nombre": "candidato", "desc_partido": "partido"})
    return _finalize(df, eleccion_id, anio, ronda)


# ------------------------------------------------------------------ REGISTRO DE FUENTES
def fuentes() -> dict:
    div2018 = RAW / "2018_R1" / "MMV_NACIONAL_PRESIDENTE_2018_1v.xlsx"
    return {
        "2006_R1": dict(fn=adapt_parquet_2014, anio=2006, ronda=1, divipol_src=div2018),
        "2010_R1": dict(fn=adapt_parquet_2014, anio=2010, ronda=1, divipol_src=div2018),
        "2010_R2": dict(fn=adapt_parquet_2014, anio=2010, ronda=2, divipol_src=div2018),
        "2014_R1": dict(fn=adapt_parquet_2014, anio=2014, ronda=1, divipol_src=div2018),
        "2014_R2": dict(fn=adapt_parquet_2014, anio=2014, ronda=2, divipol_src=div2018),
        "2022_R1": dict(fn=adapt_csv_2022, anio=2022, ronda=1,
                        path=RAW / "2022_R1" / "MMV_NACIONAL_PRESIDENTE_2022_1v.csv"),
        "2022_R2": dict(fn=adapt_csv_2022, anio=2022, ronda=2,
                        path=RAW / "2022_R2" / "MMV_NACIONAL_PRESIDENTE_2022_2v.csv"),
        "2018_R1": dict(fn=adapt_xlsx_2018, anio=2018, ronda=1, path=div2018,
                        sheet="MMV ESCRUTINIO FINAL", col_codcan="CODCAN",
                        divipol_src=div2018),
        "2018_R2": dict(fn=adapt_xlsx_2018, anio=2018, ronda=2,
                        path=RAW / "2018_R2" / "MMV_NACIONAL_PRESIDENTE_2018_2v.xlsx",
                        sheet="MVV_Votación_Mesa_Mesa_2da Vuel", col_codcan="CAN",
                        divipol_src=div2018),
    }


def procesar(ids: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    src = fuentes()
    _div2018_cache = None
    partes = []
    for eid in ids:
        s = src[eid]
        print(f"[unificar] {eid} ...")
        if s["fn"] is adapt_csv_2022:
            df = adapt_csv_2022(s["path"], eid, s["anio"], s["ronda"])
        else:  # 2018 xlsx o 2014 parquet: ambos necesitan los nombres DIVIPOL 2018
            if _div2018_cache is None:
                print("           leyendo DIVIPOL 2018 ...")
                _div2018_cache = _divipol_2018(s["divipol_src"])
            if s["fn"] is adapt_parquet_2014:
                df = adapt_parquet_2014(eid, s["anio"], s["ronda"], _div2018_cache)
            else:
                df = adapt_xlsx_2018(s["path"], s["sheet"], s["col_codcan"],
                                     eid, s["anio"], s["ronda"], _div2018_cache)
        df.to_parquet(OUT / f"fact_votos_{eid}.parquet", index=False)
        tot = df.groupby("candidato")["votos"].sum().sort_values(ascending=False)
        print(f"           municipios={df['cod_mpio'].nunique()}  filas={len(df)}  "
              f"total_votos={df['votos'].sum():,}")
        print("           top: " + " | ".join(f"{k}={v:,}" for k, v in tot.head(4).items()))
        partes.append(df)

    if partes:
        full = pd.concat(partes, ignore_index=True)
        full.to_parquet(OUT / "fact_votos_municipio.parquet", index=False)
        print(f"\n✔ unificado: {len(full):,} filas, {full['eleccion_id'].nunique()} "
              f"elecciones -> {OUT/'fact_votos_municipio.parquet'}")


def main():
    ap = argparse.ArgumentParser(description="Unifica fuentes históricas a formato único (municipio)")
    ap.add_argument("--solo", nargs="+", help="ids a procesar (def: todas)")
    args = ap.parse_args()
    ids = args.solo or ["2006_R1", "2010_R1", "2010_R2", "2014_R1", "2014_R2",
                        "2018_R1", "2018_R2", "2022_R1", "2022_R2"]
    procesar(ids)


if __name__ == "__main__":
    main()
