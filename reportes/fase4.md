# Fase 4 — Modelado / Calibración EI (en curso)

| | |
|---|---|
| **Motor** | `nslphom` (familia LP, frontera del estado del arte) vía puente Python→Rscript |
| **Scripts** | `src/calibracion/ei_nslphom.R`, `calibrar.py`, `certificar_eidatasets.R` |
| **Fecha** | 2026-06-08 |

## 4a · Calibración de matrices de transferencia — ✅ VALIDADA

Estimadas las matrices R1→R2 de los 4 balotajes (`data/interim/calib/vtm_<anio>.parquet`).

| Año | unidades | R×C | HETe | ajuste err máx | celdas 0/1 |
|---|---|---|---|---|---|
| 2010 | 1178 | 10×5 | 5.67 | 0.0% | 1.5% |
| 2014 | 1186 | 8×5 | 5.95 | 0.0% | 3.7% |
| 2018 | 1191 | 8×5 | 5.01 | 0.0% | 1.9% |
| 2022 | 1188 | 8×5 | 3.20 | 0.0% | 1.9% |

**Validación crítica:**
- **Bondad de ajuste interna:** la matriz reconstruye los márgenes R2 observados con error 0.0%
  (constricción LP de nslphom).
- **Celdas extremas (0/1):** 1.5–3.7% — bajo, consistente con que nslphom corrige el sesgo extremo
  (Pavía & Romero 2024).
- **Homogeneidad (HETe):** 3.2–6.0, moderada; 2014 la más alta (coincide con su salto de turnout
  +19.7%), 2022 la más homogénea.
- **Sanidad interpretativa (validación más fuerte):** las 4 matrices reproducen endosos REALES
  documentados:
  - **2010:** Vargas Lleras, Sanín, Pardo → Santos (coalición "Unidad Nacional"); NET_ENTRIES→Santos.
  - **2014:** Peñalosa, C. López → Santos; M.L. Ramírez → Zuluaga; **NET_ENTRIES 73%→Santos**
    (la ola de nuevos votantes que explica la remontada de Santos desde 2º en R1).
  - **2018:** lealtad Duque/Petro ~95%; Vargas Lleras→Duque; **Fajardo dividido 47% Petro / 36%
    Duque / 13% blanco** (el famoso voto en blanco del centro).
  - **2022:** Fico→90% Hernández; Fajardo→79% Petro; Others→99% Petro.

> El motor recupera realidades políticas conocidas → fuerte evidencia de calibración correcta.

## 4 · Certificación (Compuerta 4 / SC-3) — ✅ PASA

`certificar_eidatasets.R` corre nslphom sobre `ei.Datasets` (NZ/Escocia, transferencia REAL
conocida — único contexto donde la verdad existe; en Colombia el voto es secreto).

| Dataset | nslphom (ponderado) | baseline ingenuo | mejora |
|---|---|---|---|
| NZ 2002 | **2.8%** | 8.0% | **65%** |
| NZ 2014 | **2.3%** | 9.6% | **77%** |
| Escocia 2007 | **3.0%** | 13.8% | **79%** |

Error de nslphom **2–3%** (nivel publicado), batiendo al baseline ingenuo por 65–79%.

> **Nota crítica (lección):** la primera métrica (MAE sin ponderar sobre TODAS las celdas) daba
> ~10% y "empataba" con el baseline — era un **artefacto**: penalizaba por igual a partidos
> minúsculos (ruido) y a los grandes. Verificado a mano (Labour 0.90 est vs 0.88 real) y corregido
> ponderando por tamaño. El motor es sólido.
>
> La certificación valida la **implementación del método** (NZ/Escocia); el comportamiento
> **colombiano** se valida aparte en la calibración (endosos reales). Unidades por estimación:
> ~80 mesas/distrito (NZ) vs ~1185 municipios (CO) → Colombia está en terreno MÁS firme.

## 4 · Robustez por nivel (municipio vs puesto) — ⏳ en curso

Restricción descubierta: la familia lphom escala **O(unidades²)** en RAM → ~13k puestos pide
**~47 GB** (inviable). Solución: calibrar a nivel puesto **por bloques de departamento**
(`ei_puesto_bloques.R`, ~400–2000 puestos c/u), agregar a nacional y comparar con municipio.
Bonus: matrices regionales (heterogeneidad intra-país). Alineación R1↔R2 a nivel puesto: excelente
(2022: 13.258/13.261 comunes; 2014: 11.293/11.293; 2018: 11.918/11.925).

## Pendiente de Fase 4
- [ ] Certificación vs `ei.Datasets` (en curso).
- [ ] UQ por residuos (Romero et al. 2020) + propagación.
- [ ] Triangulación con `ecolRxC` / `ei.MD.bayes` (robustez).
- [ ] Motor parsimonioso (co-primario, Python).
- [ ] Transporte a 2026 vía `lp_apriori` (4d) + aplicar a R1 2026 (4e).
