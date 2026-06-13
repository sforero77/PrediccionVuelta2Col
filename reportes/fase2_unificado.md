# Fase 2 — Dataset histórico unificado (municipio)

| | |
|---|---|
| **Salida** | `data/interim/unificado/fact_votos_municipio.parquet` (52.154 filas, 6 elecciones) |
| **Unificador** | `src/model/unificar_historico.py` (un adaptador por formato) |
| **Raw en proyecto** | `data/raw/historico/{2018_R1,2018_R2,2022_R1,2022_R2}/` (gitignored) |
| **Fecha** | 2026-06-07 |

## Esquema unificado (largo, 1 fila por elección × municipio × candidato)

`eleccion_id, anio, ronda, nivel, cod_dep, cod_mun, cod_mpio, dep_nombre,
mun_nombre, codcan, candidato, codpar, partido, votos`

Códigos = **DIVIPOL Registraduría** (string, ceros a la izquierda). NO DANE → crosswalk Fase 3.

## Fuentes y adaptadores

| Elección | Origen | Formato | Adaptador |
|---|---|---|---|
| 2014 R1/R2 | `Estadisticas2014` SQLite | parquet ya extraído | `adapt_parquet_2014` |
| 2018 R1/R2 | MMV Mesa a Mesa | XLSX (88/20 MB) | `adapt_xlsx_2018` (streaming) |
| 2022 R1/R2 | MMV Mesa a Mesa | CSV cp1252 `;` (135/66 MB) | `adapt_csv_2022` |

Todos agregan **mesa → municipio**. Validación = totales nacionales ≈ resultado oficial:

| Elección | Ganador (verificado) | 2º |
|---|---|---|
| 2014 R2 | Santos 7.839.342 | Zuluaga 6.917.001 |
| 2018 R2 | Duque 10.398.689 | Petro 8.040.449 |
| 2022 R2 | Petro 11.292.758 | Hernández 10.604.656 |

(R1 de los tres años también validados en ranking y magnitudes.)

## Hallazgos

- **Un solo esquema de código territorial** en 2014/2018/2022 (DIVIPOL): la cobertura de
  nombres al cruzar 2014↔DIVIPOL-2018 es **99.9–100%** → el crosswalk por código funciona.
- **2018 trae censo** (HOMBRE/MUJERES por puesto en hoja DIVIPOL) → insumo de abstención.
- Municipios por año: 2014=1186, 2018=1191, 2022=1188 → diferencias = municipios nuevos +
  consulados (alineación/crosswalk de Fase 3).
- 4 balotajes de calibración disponibles: **2014, 2018, 2022** (+ R1) — refuerza SC-1/SC-3.

## Pendientes

1. **Normalizar nombres de candidato entre años** (`IVAN DUQUE` vs `DUQUE`, `GUSTAVO PETRO`)
   para enlazar la misma persona a través de elecciones.
2. **Crosswalk DIVIPOL→DANE** (Fase 3) — para unir con geometría MGN/2026 y alinear municipios.
3. **Censo/abstención** — usar HOMBRE/MUJERES de 2018; conseguir censo 2014/2022 (no viene en MMV 2022).
4. **Integrar 2010 (Access) y 2006 (DBF)** con sus adaptadores (validados, por extraer).
5. El ~0.1% de municipios 2014 sin nombre = territorios fuera del DIVIPOL 2018 (revisar en crosswalk).
