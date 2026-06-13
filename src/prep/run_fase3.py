#!/usr/bin/env python3
"""
FASE 3 — Orquestador: regenera toda la preparación con UN comando.
==================================================================
Corre, en orden, los 5 pasos de Fase 3 sobre el dataset unificado:
  1. crosswalk_territorial   (DIVIPOL↔DANE)
  2. dim_eleccion            (esquema estrella extendido)
  3. normalizar_candidatos   (identidad + finalistas R1↔R2)
  4. agrupar_others          ("Others" <3%)
  5. alinear_margenes        (matrices R1/R2 por balotaje)

Requisito previo: Fase 2 (ingesta + unificación) ya corrida:
    python -m src.model.unificar_historico
    python -m src.ingest.puestos_2026     (censo/coords 2026)

Uso: python -m src.prep.run_fase3
"""
from __future__ import annotations
import importlib

PASOS = [
    ("1 · crosswalk territorial", "src.prep.crosswalk_territorial"),
    ("2 · dim_eleccion", "src.prep.dim_eleccion"),
    ("5 · normalizar candidatos", "src.prep.normalizar_candidatos"),
    ("3 · agrupar Others", "src.prep.agrupar_others"),
    ("4 · alinear márgenes R1/R2", "src.prep.alinear_margenes"),
]


def main():
    for titulo, mod in PASOS:
        print(f"\n{'='*70}\nFASE 3 — PASO {titulo}\n{'='*70}")
        importlib.import_module(mod).main()
    print(f"\n{'='*70}\n✔ FASE 3 COMPLETA — salidas en data/interim/prep/\n{'='*70}")


if __name__ == "__main__":
    main()
