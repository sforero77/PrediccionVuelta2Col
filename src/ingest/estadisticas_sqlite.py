#!/usr/bin/env python3
"""
INGESTA — Estadísticas Electorales Registraduría (software histórico, SQLite)
=============================================================================
Extrae resultados presidenciales de las bases SQLite del software
"Estadisticas<AÑO>" de la Registraduría (instalado/en CD), SIN abrir la app Java.

Familia de esquema (verificada en 2014; misma forma en otros años del software):
    candidat / partpoli            -> identidad de candidatos y partidos
    divipoli                       -> árbol territorial (depto>mpio>zona>puesto) + mesas
    x_resum_nacional               -> resumen nacional (1 fila por opción)
    x_resum_dpto_XX                -> por departamento   (XX = código depto interno)
    x_resum_municipio_XX           -> por municipio   <== nivel de calibración EI
    x_resum_zona_XX                -> por zona
    x_resum_puesto_XX              -> por puesto de votación (puntos -> capa H3)
    votacion_XX                    -> crudo a nivel MESA (no se usa por defecto)

Salida (esquema estrella LARGO, extendido con dimensión `eleccion`):
    data/interim/historico/<eleccion_id>/
        fact_resultado_<nivel>.parquet   # 1 fila por (territorio x candidato)
        dim_candidato.parquet
        dim_territorio_divipol.parquet   # árbol nativo (para crosswalk a DANE, Fase 3)
        reconciliacion.csv               # prueba de Compuerta 2 (suma nivel == nacional)

CONVENCIONES (heredadas del proyecto, ver AGENT.md):
    - Códigos territoriales como STRING con ceros a la izquierda (nunca int).
    - Datos en UTF-8 (el "mojibake" en consola Windows es solo display: usar PYTHONUTF8=1).
    - Códigos son DIVIPOL interno de la Registraduría, NO DANE -> crosswalk en Fase 3.
    - Si la reconciliación nivel->nacional no da dif 0, se DETIENE (no se imputa nada).

Uso:
    python -m src.ingest.estadisticas_sqlite \
        --db "C:/Estadisticas2014/db/Estadisticas1.db" \
        --eleccion 2014_R1 --anio 2014 --ronda 1 \
        --niveles municipio puesto
"""
from __future__ import annotations
import argparse
import sqlite3
from pathlib import Path

import pandas as pd

# nivel -> (patrón de tabla en sqlite_master, columnas-id que forman la llave territorial)
NIVELES = {
    "nacional":     ("x_resum_nacional",      []),
    "departamento": ("x_resum_dpto_%",        ["depto"]),
    "municipio":    ("x_resum_municipio_%",   ["depto", "mpio"]),
    "zona":         ("x_resum_zona_%",        ["depto", "mpio", "zona"]),
    "puesto":       ("x_resum_puesto_%",      ["depto", "mpio", "zona", "puesto"]),
}
# ancho de cero-relleno por componente de código (depto hasta 88; resto holgado)
PAD = {"depto": 2, "mpio": 3, "zona": 3, "puesto": 3}


def _connect(db_path: str) -> sqlite3.Connection:
    """Conexión SQLite con text_factory por defecto (los datos ya son UTF-8 sanos)."""
    return sqlite3.connect(db_path)


def _tablas(con: sqlite3.Connection, patron: str) -> list[str]:
    cur = con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE ? ORDER BY name",
        (patron,),
    )
    return [r[0] for r in cur.fetchall()]


def _fmt_comp(val, width: int) -> str:
    """Formatea un componente del código con ceros a la izquierda.

    Los componentes numéricos (depto/mpio/zona) se cero-rellenan como entero;
    el puesto puede ser ALFANUMÉRICO (p.ej. 'A4' en puestos especiales/exterior),
    en cuyo caso se cero-rellena como string.
    """
    s = str(val).strip()
    try:
        return f"{int(float(s)):0{width}d}"
    except (ValueError, TypeError):
        return s.zfill(width)


def _cod_div(row: pd.Series, key_cols: list[str]) -> str:
    """Llave territorial compuesta, string con ceros a la izquierda. '' para nacional."""
    return "".join(_fmt_comp(row[c], PAD[c]) for c in key_cols)


def leer_nivel(con: sqlite3.Connection, nivel: str) -> pd.DataFrame:
    """Lee y normaliza un nivel a formato largo (1 fila por territorio x candidato)."""
    patron, key_cols = NIVELES[nivel]
    if nivel == "nacional":
        tablas = ["x_resum_nacional"]
    else:
        tablas = _tablas(con, patron)
    if not tablas:
        raise RuntimeError(f"No hay tablas para nivel '{nivel}' (patrón {patron}).")

    sel_cols = ["corp", *key_cols, "candidato", "desc_candidato",
                "partido", "desc_partido", "votos", "porc_part_mesa"]
    union = " UNION ALL ".join(f"SELECT {', '.join(sel_cols)} FROM {t}" for t in tablas)
    df = pd.read_sql(union, con)

    # llave territorial + código de depto padre (string, ceros a la izquierda)
    if key_cols:
        df["cod_div"] = df.apply(lambda r: _cod_div(r, key_cols), axis=1)
        df["cod_div_dpto"] = df["depto"].map(lambda d: f"{int(d):0{PAD['depto']}d}")
    else:
        df["cod_div"] = ""          # nacional
        df["cod_div_dpto"] = None
    df["codcan"] = df["candidato"].astype(int).astype(str)
    df["codpar"] = df["partido"].astype(int).astype(str)
    df["votos"] = df["votos"].fillna(0).astype(int)
    df["nivel"] = nivel
    return df


def dim_candidato(con: sqlite3.Connection) -> pd.DataFrame:
    """Identidad de candidatos a partir del resumen nacional (nombre + partido + tipo)."""
    df = pd.read_sql(
        "SELECT candidato AS codcan, desc_candidato, partido AS codpar, desc_partido "
        "FROM x_resum_nacional", con)
    df["codcan"] = df["codcan"].astype(int).astype(str)
    df["codpar"] = df["codpar"].astype(int).astype(str)
    # tipo de opción: candidato real vs voto especial (blanco/nulo/no marcado)
    especiales = {"996": "blanco", "997": "nulo", "998": "no_marcado"}
    df["tipo"] = df["codcan"].map(lambda c: especiales.get(c, "candidato"))
    df["nombre"] = df["desc_candidato"].str.replace(r"\s*\.\s*$", "", regex=True).str.strip()
    return df[["codcan", "nombre", "codpar", "desc_partido", "tipo"]]


def dim_territorio_divipol(con: sqlite3.Connection) -> pd.DataFrame:
    """Árbol territorial nativo (DIVIPOL Registraduría). Insumo del crosswalk a DANE.

    NOTA: dipopoho/dipopomu se conservan con su nombre crudo; su semántica (¿censo?,
    ¿votantes?) NO está confirmada -> NO usar como censo de abstención sin validar.
    """
    df = pd.read_sql(
        "SELECT dipon1dp AS n1, dipon2dp AS n2, dipon3dp AS n3, dipon4dp AS n4, "
        "dipon5dp AS n5, dipon8dp AS cod_puesto, diponodp AS nombre, "
        "dipopoho, dipopomu, diponome AS mesas FROM divipoli", con)
    # las columnas de jerarquía están declaradas 'number' pero SQLite guarda valores
    # mixtos (algunos alfanuméricos como 'V9') -> normalizar a string para parquet.
    for c in ["n1", "n2", "n3", "n4", "n5", "cod_puesto"]:
        df[c] = df[c].astype(str).str.strip()
    return df


def extraer(db_path: str, eleccion_id: str, anio: int, ronda: int,
            niveles: list[str], out_root: Path) -> None:
    con = _connect(db_path)
    try:
        out = out_root / "historico" / eleccion_id
        out.mkdir(parents=True, exist_ok=True)

        # referencia nacional (para reconciliar todos los niveles)
        nac = leer_nivel(con, "nacional")
        nac_por_can = nac.groupby("codcan")["votos"].sum()
        total_nac = int(nac_por_can.sum())

        recon_rows = []
        for nivel in niveles:
            df = leer_nivel(con, nivel)
            df.insert(0, "eleccion_id", eleccion_id)
            df.insert(1, "anio", anio)
            df.insert(2, "ronda", ronda)
            keep = ["eleccion_id", "anio", "ronda", "nivel", "cod_div", "cod_div_dpto",
                    "codcan", "codpar", "votos", "porc_part_mesa"]
            df[keep].to_parquet(out / f"fact_resultado_{nivel}.parquet", index=False)

            # --- reconciliación contra el nacional (Compuerta 2: tolerancia 0) ---
            por_can = df.groupby("codcan")["votos"].sum()
            dif = (por_can - nac_por_can).fillna(por_can).abs()
            dif_total = int(df["votos"].sum() - total_nac)
            ok = bool((dif == 0).all()) and dif_total == 0
            recon_rows.append({"nivel": nivel, "territorios": df["cod_div"].nunique(),
                               "filas": len(df), "total_votos": int(df["votos"].sum()),
                               "total_nacional": total_nac, "dif_total": dif_total,
                               "candidatos_con_dif": int((dif != 0).sum()),
                               "reconcilia": ok})
            estado = "OK dif=0" if ok else f"¡FALLA! dif_total={dif_total}"
            print(f"  [{nivel:12s}] {df['cod_div'].nunique():>5} territorios, "
                  f"{len(df):>6} filas -> reconciliación: {estado}")
            if not ok:
                raise RuntimeError(
                    f"Reconciliación FALLIDA en nivel '{nivel}' ({eleccion_id}). "
                    f"No se imputa nada: revisar fuente.")

        dim_candidato(con).to_parquet(out / "dim_candidato.parquet", index=False)
        dim_territorio_divipol(con).to_parquet(out / "dim_territorio_divipol.parquet", index=False)
        pd.DataFrame(recon_rows).to_csv(out / "reconciliacion.csv", index=False)
        print(f"  ✔ {eleccion_id}: escrito en {out}")
    finally:
        con.close()


def main():
    ap = argparse.ArgumentParser(description="Ingesta histórica Estadísticas Registraduría (SQLite)")
    ap.add_argument("--db", required=True, help="ruta a la base SQLite (p.ej. Estadisticas1.db)")
    ap.add_argument("--eleccion", required=True, help="id de elección (p.ej. 2014_R1)")
    ap.add_argument("--anio", type=int, required=True)
    ap.add_argument("--ronda", type=int, required=True, choices=[1, 2])
    ap.add_argument("--niveles", nargs="+", default=["municipio"],
                    choices=list(NIVELES), help="niveles a extraer")
    ap.add_argument("--out", default="data/interim", help="raíz de salida")
    args = ap.parse_args()

    print(f"[ingesta] {args.eleccion}  (año {args.anio}, ronda {args.ronda})  <- {args.db}")
    extraer(args.db, args.eleccion, args.anio, args.ronda, args.niveles, Path(args.out))


if __name__ == "__main__":
    main()
