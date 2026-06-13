# Inventario de datos — estado de consolidación (raw → parquet)

| | |
|---|---|
| **Formato único** | **Parquet** (todo lo transformado). Raw copiado dentro del proyecto. |
| **Fecha** | 2026-06-07 |
| **Regla** | Nada se versiona en git (data/ gitignored); todo regenerable con un comando. |

## Resumen ejecutivo

- **Ruta crítica (calibración 2014/2018/2022 + objetivo 2026): CONSOLIDADA y VALIDADA.**
- **Pista paralela (2010, 2006): raw en proyecto y validada legible; parquet PENDIENTE.**

## Fuentes

| Elección | Rol | Raw (en proyecto) | Formato origen | Parquet | Validación |
|---|---|---|---|---|---|
| **2026 R1** | 🎯 objetivo | `data/raw/2026/modelo_2026r1/` | parquet (proy. previo) | `data/interim/2026/resultados_municipio_2026r1.parquet` | De la Espriella 10.361.499 / Cepeda 9.688.361 ✓ |
| **2026 puntos+censo** | objetivo (abstención/coords) | `data/raw/2026/DIVIPOLE_PRESIDENTE_31_MAYO.xlsx` | xlsx | `data/interim/2026/puestos_2026.parquet`, `censo_municipio_2026.parquet` | censo=41.421.973 = **exacto** vs oficial ✓; 13.487 puestos con lat/lon |
| **2022 R1/R2** | calibración (balotaje) | `data/raw/historico/2022_R*/` | CSV cp1252 | `data/interim/unificado/` | R2 Petro 11.292.758 / Hernández 10.604.656 ✓ |
| **2018 R1/R2** | calibración (balotaje) | `data/raw/historico/2018_R*/` | XLSX | `data/interim/unificado/` | R2 Duque 10.398.689 / Petro 8.040.449 ✓ |
| **2014 R1/R2** | calibración (balotaje) | `C:\Estadisticas2014\db\` (SQLite, externo) | SQLite | `data/interim/historico/2014_R*/` + unificado | reconcilia municipio→nacional **dif=0** ✓ |
| **2010 R1/R2** | calibración (D4) | `data/raw/_msi2010/Data/` | Access .mdb (33 deptos) | ⏳ PENDIENTE | legible (pyodbc); corp 4=R1, 9=R2; Santos/Mockus ✓ |
| **2006 R1** | contexto (sin R2) | `data/raw/2006/datos/` | FoxPro DBF | ⏳ PENDIENTE | legible (pyogrio); `tb_votacion` corp '03' |
| **Geometría MGN 2024** | display/crosswalk | `data/raw/geo/MGN_ADM_MPIO_GRAFICO.*` | shapefile | (a parquet en Fase 3) | — |

## Esquema unificado (nivel municipio) — `data/interim/unificado/fact_votos_municipio.parquet`

`eleccion_id, anio, ronda, nivel, cod_dep, cod_mun, cod_mpio, dep_nombre, mun_nombre,
codcan, candidato, codpar, partido, votos` — **52.154 filas, 6 elecciones** (2014/2018/2022 ×R1/R2).

**Clave:** 2014/2018/2022/2026 comparten el código **DIVIPOL** Registraduría (no DANE) →
alineación inter-año por código ya funciona (99.9–100% cobertura de nombres al cruzar).

## Pendientes de consolidación
1. **2010 → parquet**: extractor Access (iterar 33 `.mdb` por depto; mapear su código municipal
   compuesto al DIVIPOL). Es el balotaje extra (Santos/Mockus).
2. **2006 → parquet**: extractor DBF (`tb_votacion` corp '03'). Solo R1.
3. **Geometría MGN → parquet** + crosswalk DIVIPOL→DANE (Fase 3; el 2026 ya trae ambos códigos).
4. **Censo histórico** para abstención: 2018 ✓ (HOMBRE/MUJERES), 2026 ✓; falta 2014/2022.
