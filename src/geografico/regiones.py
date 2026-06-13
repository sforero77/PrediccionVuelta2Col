#!/usr/bin/env python3
"""
FASE 6+ · Modelo REGIONAL — utilidades de regiones y márgenes por bloque
========================================================================
Mapea departamentos (nombre, del crosswalk) a regiones naturales y construye los
márgenes municipio × bloque (R1 y R2) por balotaje, para calibrar EI POR REGIÓN.
"""
from __future__ import annotations
import unicodedata
from pathlib import Path
import pandas as pd
from src.transporte.transporte_relativo import M, ROWS, COLS, margenes

PREP = Path("data/interim/prep")


def _n(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    return " ".join(s.split())


# departamento (nombre normalizado) → región natural
REGION = {}
for r, deps in {
    "CARIBE": ["ATLANTICO", "BOLIVAR", "CESAR", "CORDOBA", "LA GUAJIRA", "GUAJIRA",
               "MAGDALENA", "SUCRE", "SAN ANDRES"],
    "ANDINA": ["ANTIOQUIA", "BOYACA", "CALDAS", "CUNDINAMARCA", "HUILA", "NORTE DE SAN",
               "NORTE DE SANTANDER", "QUINDIO", "RISARALDA", "SANTANDER", "TOLIMA",
               "BOGOTA", "BOGOTA D C", "BOGOTA DC"],
    "PACIFICA": ["CAUCA", "CHOCO", "NARINO", "VALLE", "VALLE DEL CAUCA"],
    "LLANOS_AMAZONIA": ["ARAUCA", "CASANARE", "META", "VICHADA", "AMAZONAS", "CAQUETA",
                        "GUAINIA", "GUAVIARE", "PUTUMAYO", "VAUPES"],
}.items():
    for d in deps:
        REGION[_n(d)] = r


def region_de_municipio() -> pd.Series:
    cw = pd.read_parquet(PREP / "crosswalk_territorial.parquet")[["cod_mpio", "dep_nombre"]]
    cw["region"] = cw["dep_nombre"].map(lambda d: REGION.get(_n(d), "OTRO"))
    return cw.set_index("cod_mpio")["region"]


def r2_blocs(anio) -> pd.DataFrame:
    """Márgenes R2 por municipio × rol de bloque (FIN_R, FIN_L, especiales)."""
    r2 = pd.read_parquet(PREP / f"balotaje_{anio}_R2.parquet")
    cmap = M[anio]["col"]
    out = pd.DataFrame(0.0, index=r2.index, columns=COLS)
    for c in r2.columns:
        cc = cmap.get(c)
        if cc in COLS:
            out[cc] += r2[c].values
    return out


if __name__ == "__main__":
    reg = region_de_municipio()
    print("Municipios por región (crosswalk):")
    print(reg.value_counts().to_string())
    print("\nPor balotaje, municipios con región asignada (R1):")
    for a in [2010, 2014, 2018, 2022]:
        m = margenes(a); r = reg.reindex(m.index).fillna("OTRO")
        print(f"  {a}: {r.value_counts().to_dict()}")
