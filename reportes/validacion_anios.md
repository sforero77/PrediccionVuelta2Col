# Validación de todos los años (2006–2026)

| | |
|---|---|
| **Script** | `src/model/validar_anios.py` (regenerable) |
| **Dataset** | `data/interim/unificado/fact_votos_municipio.parquet` + `data/interim/2026/` |
| **Resultado** | **10/10 ganador correcto** vs resultado oficial |
| **Fecha** | 2026-06-07 |

## Tabla de validación

| Elección | Municipios | Cand. reales | Total votos | Ganador | % | Segundo | % | Cobertura | OK |
|---|---|---|---|---|---|---|---|---|---|
| 2006 R1 | 1169 | 7 | 12.041.737 | Uribe | 63.6 | Gaviria | 22.5 | 100% | ✔ |
| 2010 R1 | 1178 | 9 | 14.781.020 | Santos | 47.4 | Mockus | 21.8 | 100% | ✔ |
| 2010 R2 | 1178 | 2 | 13.296.924 | Santos | 71.6 | Mockus | 28.4 | 100% | ✔ |
| 2014 R1 | 1186 | 5 | 13.222.354 | Zuluaga | 31.1 | Santos | 27.4 | 99.9% | ✔ |
| 2014 R2 | 1186 | 2 | 15.818.214 | Santos | 53.1 | Zuluaga | 46.9 | 99.9% | ✔ |
| 2018 R1 | 1191 | 7 | 19.643.676 | Duque | 40.1 | Petro | 25.6 | 100% | ✔ |
| 2018 R2 | 1191 | 2 | 19.536.404 | Duque | 56.4 | Petro | 43.6 | 100% | ✔ |
| 2022 R1 | 1188 | 8 | 21.442.300 | Petro | 41.1 | Hernández | 28.7 | 100% | ✔ |
| 2022 R2 | 1188 | 2 | 22.689.034 | Petro | 51.6 | Hernández | 48.4 | 100% | ✔ |
| 2026 R1 | 1189 | 13 | 23.278.359 | De la Espriella | 44.5 | Cepeda | 41.6 | 100% | 🎯 |

> % es sobre **candidatos reales** (excluye blanco/nulo/no marcado); ranking y márgenes calzan
> con el oficial. Cobertura = % de municipios que cruzan a nombre por código DIVIPOL (salud del
> crosswalk inter-año).

## Lectura

- **Set de calibración: 4 balotajes con R1+R2 observadas** → 2010, 2014, 2018, 2022. Es un set
  fuerte para el backtest (SC-1) y la certificación (SC-3). 2006 es R1 (sin balotaje, contexto).
- **Códigos DIVIPOL consistentes 2006→2026** (cobertura ≥99.9%). El ~0.1% restante = municipios
  creados después o exterior; se resuelve en el crosswalk de Fase 3.
- **2026 (objetivo):** De la Espriella 44.5% vs Cepeda 41.6% en R1 (sobre candidatos reales).

## Estado de datos (todo en parquet, formato único)

Todas las fuentes (2006 DBF, 2010 Access, 2014 SQLite, 2018 xlsx, 2022 csv, 2026 xlsx+previo)
quedan extraídas, normalizadas a `cod_mpio` DIVIPOL y unificadas. Raw dentro del proyecto.
Extractores: `estelec_dbf.py`, `convotoest_access.py`, `estadisticas_sqlite.py`,
`unificar_historico.py`, `puestos_2026.py`.
