#!/usr/bin/env python3
"""
FASE 3 — Crosswalk territorial DIVIPOL ↔ DANE (+ validación crítica)
====================================================================
Construye el puente entre el código DIVIPOL (Registraduría, usado por TODOS los años
2006–2026) y el código DANE (MGN/geometría), y lo VALIDA como si se replicara a mano:
  - puente DIVIPOL→DANE desde dim_territorio 2026 (depto DANE + 3 díg. municipio)
  - DANE→nombre/geometría desde MGN 2024 (mpio_cdpmp)
  - conteo de municipios reales por año vs oficial
  - concordancia de nombres DIVIPOL vs DANE (chequeo manual)
  - caracterización de huérfanos (exterior / cambios territoriales)

Salida: data/interim/prep/crosswalk_territorial.parquet
        data/interim/prep/crosswalk_validacion.md

Uso: python -m src.prep.crosswalk_territorial
"""
from __future__ import annotations
import unicodedata
from pathlib import Path
import pandas as pd
import geopandas as gpd

OUT = Path("data/interim/prep")

# Overrides manuales con alta confianza (auditados a mano). DIVIPOL usa dept 56 para el
# archipiélago de San Andrés, pero DANE usa dept 88 (que en Registraduría es "exterior").
OVERRIDE_DANE = {
    "56001": "88001",   # San Andrés  (DANE 88001)
    "56004": "88564",   # Providencia (DANE 88564)
}
# Sin DANE por REALIDAD TERRITORIAL (auditado; NO se fabrica código):
NOTAS_SIN_DANE = {
    "17082": "Nuevo Belén de Bajirá (Chocó): en disputa territorial Chocó–Antioquia; "
             "DANE no lo reconoce como municipio. Solo en 2026.",
    "50050": "Mapiripana (Guainía): ANM absorbida por Barrancominas (DANE 94343) ~2019. "
             "Presente 2006–2018; no existe como unidad en MGN 2024.",
}
UNIF = Path("data/interim/unificado/fact_votos_municipio.parquet")
DOSE = Path("data/interim/2026/resultados_municipio_2026r1.parquet")
DIM2026 = Path("data/raw/2026/modelo_2026r1/dim_territorio.parquet")
MGN = Path("data/raw/geo/MGN_ADM_MPIO_GRAFICO.shp")


def norm(s) -> str:
    """Normaliza nombre: mayúsculas, sin tildes, sin puntuación, espacios colapsados."""
    if s is None or (isinstance(s, float)):
        return ""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    s = "".join(c if c.isalnum() else " " for c in s.upper())
    return " ".join(s.split())


def construir():
    # --- puente DIVIPOL->DANE desde dim_territorio 2026 ---
    g = gpd.read_parquet(DIM2026)
    dep = (g[g["nivel"] == "departamento"][["cod_reg", "cod_dane"]]
           .rename(columns={"cod_reg": "cod_reg_dpto", "cod_dane": "dane_dpto"}))
    mun = g[g["nivel"] == "municipio"][["cod_reg", "cod_dane", "cod_reg_dpto"]].copy()
    mun = mun.merge(dep, on="cod_reg_dpto", how="left")
    mun["dane"] = mun["dane_dpto"].astype(str) + mun["cod_dane"].astype(str)
    puente = mun[["cod_reg", "dane"]].rename(columns={"cod_reg": "cod_mpio"})

    # --- nombres DIVIPOL desde el unificado (moda por código) ---
    u = pd.read_parquet(UNIF)[["cod_mpio", "dep_nombre", "mun_nombre", "anio"]]
    nom = (u.dropna(subset=["mun_nombre"]).groupby("cod_mpio")
             .agg(mun_nombre=("mun_nombre", lambda s: s.mode().iloc[0]),
                  dep_nombre=("dep_nombre", lambda s: s.mode().iloc[0])).reset_index())
    presencia = u.groupby("cod_mpio")["anio"].agg(lambda s: sorted(set(s))).rename("anios")

    # universo de municipios: histórico ∪ 2026
    d2026 = pd.read_parquet(DOSE)["cod_mpio"].unique()
    universo = sorted(set(u["cod_mpio"]) | set(d2026))
    cw = pd.DataFrame({"cod_mpio": universo})
    cw["cod_dep"] = cw["cod_mpio"].str[:2]
    cw["es_exterior"] = cw["cod_dep"] == "88"
    cw = cw.merge(puente, on="cod_mpio", how="left").merge(nom, on="cod_mpio", how="left")
    cw = cw.merge(presencia, on="cod_mpio", how="left")
    cw["en_2026"] = cw["cod_mpio"].isin(d2026)

    # procedencia del DANE + overrides manuales auditados
    cw["dane_fuente"] = cw["dane"].notna().map({True: "puente_2026", False: "sin_puente"})
    ov = cw["cod_mpio"].map(OVERRIDE_DANE)
    cw.loc[ov.notna(), "dane_fuente"] = "override_manual"
    cw["dane"] = cw["dane"].where(ov.isna(), ov)
    cw["nota"] = cw["cod_mpio"].map(NOTAS_SIN_DANE)

    # --- MGN: DANE -> nombre oficial + tipo ---
    mgn = gpd.read_file(MGN, columns=["mpio_cdpmp", "mpio_cnmbr", "dpto_cnmbr", "mpio_tipo"])
    mgn = pd.DataFrame(mgn.drop(columns="geometry"))
    mgn = mgn.rename(columns={"mpio_cdpmp": "dane", "mpio_cnmbr": "mgn_mun",
                              "dpto_cnmbr": "mgn_dpto", "mpio_tipo": "mgn_tipo"})
    cw = cw.merge(mgn, on="dane", how="left")
    cw["dane_en_mgn"] = cw["mgn_mun"].notna()
    cw["nombre_coincide"] = cw.apply(
        lambda r: norm(r["mun_nombre"]) == norm(r["mgn_mun"]) if r["dane_en_mgn"] else None, axis=1)
    return cw, mgn


def validar(cw: pd.DataFrame, mgn: pd.DataFrame) -> list[str]:
    L = []
    real = cw[~cw["es_exterior"]]
    # V1 — puente: municipios reales con DANE asignado
    sin_dane = real[real["dane"].isna()]
    L.append(f"**V1 · Puente DIVIPOL→DANE:** {real['dane'].notna().sum()}/{len(real)} municipios "
             f"reales con DANE; sin puente: {len(sin_dane)} {sorted(sin_dane['cod_mpio'])[:10]}")
    # V2 — DANE válido en MGN
    no_mgn = real[real["dane"].notna() & ~real["dane_en_mgn"]]
    L.append(f"**V2 · DANE existe en MGN:** {real['dane_en_mgn'].sum()}/{len(real)}; "
             f"DANE no hallado en MGN: {len(no_mgn)} {sorted(no_mgn['cod_mpio'])[:10]}")
    # V3 — concordancia de nombres (chequeo manual)
    conname = real[real["dane_en_mgn"]]
    coincide = conname["nombre_coincide"].sum()
    disc = conname[conname["nombre_coincide"] == False][["cod_mpio", "dane", "mun_nombre", "mgn_mun"]]
    L.append(f"**V3 · Nombres DIVIPOL vs DANE/MGN:** coinciden {coincide}/{len(conname)} "
             f"({100*coincide/len(conname):.1f}%); discrepancias: {len(disc)} (ver tabla abajo)")
    # V4 — conteo por año (excl. exterior) vs MGN
    u = pd.read_parquet(UNIF)
    poranio = (u[~u["cod_mpio"].str.startswith("88")].groupby("anio")["cod_mpio"].nunique())
    L.append(f"**V4 · Municipios reales por año (excl. exterior):** "
             + ", ".join(f"{a}={n}" for a, n in poranio.items())
             + f" | MGN 2024={(mgn['mgn_tipo'].notna()).sum()} unidades "
             f"(de las cuales tipo=MUNICIPIO: {(mgn['mgn_tipo']=='MUNICIPIO').sum()})")
    # V5 — huérfanos: códigos sin DANE y no exterior
    huer = cw[~cw["es_exterior"] & cw["dane"].isna()]
    L.append(f"**V5 · Huérfanos (real, sin DANE):** {len(huer)} → {sorted(huer['cod_mpio'])} "
             f"(candidatos a cambios territoriales / áreas no municipalizadas)")
    return L, disc


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cw, mgn = construir()
    cw.to_parquet(OUT / "crosswalk_territorial.parquet", index=False)
    lineas, disc = validar(cw, mgn)

    print(f"crosswalk: {len(cw)} códigos (exterior: {cw['es_exterior'].sum()}, "
          f"reales: {(~cw['es_exterior']).sum()})\n")
    for l in lineas:
        print(" -", l.replace("**", ""))

    with open(OUT / "crosswalk_validacion.md", "w", encoding="utf-8") as f:
        f.write("# Fase 3 · Crosswalk territorial — validación crítica\n\n")
        f.write(f"Total códigos DIVIPOL: {len(cw)} (exterior 88: {cw['es_exterior'].sum()}, "
                f"reales: {(~cw['es_exterior']).sum()}).\n\n")
        for l in lineas:
            f.write(f"- {l}\n")
        f.write("\n## Discrepancias de nombre (revisión manual)\n\n")
        if len(disc):
            f.write(disc.to_markdown(index=False))
        else:
            f.write("Ninguna.\n")
    print(f"\n✔ -> {OUT}/crosswalk_territorial.parquet + crosswalk_validacion.md")


if __name__ == "__main__":
    main()
