# Fase 3 — Preparación de datos (en curso)

| | |
|---|---|
| **Objetivo** | Dejar el dato listo para modelar (Fase 4): crosswalk, dim eleccion, "Others", alinear márgenes R1/R2, normalizar nombres. |
| **Validación** | Cada paso se valida críticamente (replicación manual). |
| **Fecha** | 2026-06-07 |

## Paso 1 · Crosswalk territorial DIVIPOL↔DANE — ✅ VALIDADO

Script: `src/prep/crosswalk_territorial.py` → `data/interim/prep/crosswalk_territorial.parquet`
(+ `crosswalk_validacion.md`).

**Hallazgo base:** TODOS los años (2006–2026) usan el código **DIVIPOL** Registraduría; el puente
a **DANE** sale de `dim_territorio` 2026 (DANE depto + 3 díg. municipio); DANE→geometría/nombre
desde **MGN 2024** (1121 unidades).

**Validación crítica:**
- **V1 — Puente:** 1121/1123 municipios reales con DANE.
- **V2 — DANE válido en MGN:** 1121/1121 (ningún DANE inventado/erróneo).
- **V3 — Nombres:** 93% coinciden exacto; el 7% restante (78) son **cosméticos** (auditados:
  tildes, nombres oficiales largos vs cortos, alias en paréntesis) con el DANE **correcto**
  (verificado a mano: Buga→76111, Tumaco→52835, Mompox→13468, Cúcuta→54001).
- **V4 — Conteo por año vs oficial:** 2006=1117 · 2010/2014/2018=1122 · 2022=1121, contra MGN 2024
  =1121 (1102 municipios + 19 ANM). Las diferencias son cambios territoriales reales (municipios
  nuevos post-2006).
- **V5 — Sin DANE:** 73 exterior `88xxx` (esperado, no son municipios DANE) + **2 casos
  territoriales documentados, NO errores:**
  - `17082` **Nuevo Belén de Bajirá** (Chocó): en disputa Chocó–Antioquia; DANE no lo reconoce. Solo 2026.
  - `50050` **Mapiripana** (Guainía): ANM absorbida por Barrancominas (94343) ~2019. Solo 2006–2018.

**Corrección manual auditada:** DIVIPOL usa dept `56` para San Andrés/Providencia, pero DANE usa
`88` (que en Registraduría es "exterior") → override `56001→88001`, `56004→88564` (verificados en MGN).

> **Compuerta 3 · crosswalk:** ✅ validado vs conteos oficiales; sin huérfanos no explicados.

## Paso 2 · dim_eleccion — ✅ VALIDADO
`src/prep/dim_eleccion.py` → `dim_eleccion.parquet`. 10 elecciones (2006–2026); conteos de
municipios y totales **cuadran con el fact** (assert OK). 4 años de calibración (R1+R2): 2010/2014/2018/2022.

## Paso 5 · Normalización + identidad de candidatos — ✅ VALIDADO
`src/prep/normalizar_candidatos.py` → `dim_candidato_unificado.parquet`, `finalistas_r1_r2.parquet`.
Enlace finalista R2→R1 en cada balotaje: **exactamente 2 por balotaje, todos top-2 de R1, ≥1 token
de apellido**. Casos correctos (incl. 2014 Santos 2º en R1→ganó R2). Petro recurrente en 3 años.
*Limitación honesta:* `persona_id` entre años imperfecto para Santos (variante de nombre); NO afecta
la EI (calibra cada balotaje por separado).

## Paso 3 · "Others" (<3%) — ✅ VALIDADO
`src/prep/agrupar_others.py` → `fact_opciones_municipio.parquet`. Umbral 3% uniforme en 10 elecciones;
**finalistas nunca agrupados**; **votos conservados** (sin pérdida); share OTHERS máx 2.6%.
Dimensión R: R1 = 4–7 opciones de candidato + OTHERS; R2 = 2 finalistas.

## Paso 4 · Alinear márgenes R1↔R2 — ✅ VALIDADO
`src/prep/alinear_margenes.py` → `balotaje_<año>_R{1,2}.parquet`. **100% de municipios con pareja
R1↔R2** en los 4 balotajes (soloR1=0, soloR2=0). Cambios de turnout reales y verificados:
2010 −10.2% · **2014 +19.7%** (gran movilización R2; 477 muni >30% — reto genuino para la EI) ·
2018 ~0 · 2022 +6.0%. `nslphom` absorbe estas entradas/salidas (Romero et al.).

---

## ✅ Compuerta 3 — PASADA

- [x] **Crosswalk validado vs conteos oficiales** (1121/1123; 2 excepciones territoriales documentadas).
- [x] **Márgenes consistentes/completos por unidad** (100% pareja R1↔R2 en los 4 balotajes).
- [x] **"Others" uniforme** (3% en todas; finalistas intactos; votos conservados).
- [x] **Dataset regenerable con un comando** — `python -m src.prep.run_fase3`.

**Listo para Fase 4 (modelado/calibración EI).** Insumos: `balotaje_<año>_R{1,2}.parquet` (matrices
municipio×opción), `finalistas_r1_r2.parquet`, `crosswalk_territorial.parquet`, `dim_eleccion.parquet`.
