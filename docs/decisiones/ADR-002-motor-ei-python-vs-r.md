# ADR-002 — Motor de inferencia ecológica: Python (PyEI) vs R (nslphom)

| | |
|---|---|
| **Estado** | 🟢 ACTUALIZADO — R validado en la máquina; recomendación cambia a Opción A |
| **Fecha** | 2026-06-07 |
| **Contexto** | Decisión de Fase 4 (puente R↔Python), adelantada por pregunta del equipo |

> ## ⚠️ ACTUALIZACIÓN (2026-06-07) — R quedó validado
> El equipo instaló **R 4.6.0 + RStudio**. Validado de extremo a extremo:
> `lphom 0.3.5-7` instala y carga; **`nslphom` ejecuta y recupera la matriz exacta**;
> y el **puente Python→`Rscript` por subproceso funciona** (sin `rpy2`).
> ⇒ **La recomendación cambia a la Opción A** (R `nslphom`, la frontera LP del plan original),
> pero con el **puente por subproceso `Rscript`** (NO `rpy2`, que es lo frágil en Windows):
> Python escribe parquet/csv → `Rscript` corre la EI → Python lee el resultado.
> PyEI (Opción B) queda como **triangulación/fallback** en Python. El motor parsimonioso
> sigue en Python como red de seguridad. La sección de abajo queda como registro del análisis previo.

## Problema

El plan (Anexo A §7) dejó pendiente el puente: `rpy2` + R (`nslphom` de `lphom`, la frontera
LP de la inferencia ecológica) **vs.** Python puro con PyEI (bayesiano R×C, top-3 pero no LP).
Pregunta del equipo: ¿por qué R y no todo en Python?

## Fuerzas

- **A favor de R (`nslphom`):** es el método "frontera" exacto, certificable contra `ei.Datasets`
  con los errores publicados (Compuerta 4); corrige el sesgo de celdas extremas.
- **En contra de R:** `rpy2` en Windows es la pieza más frágil del stack; instalar R + `lphom` +
  el puente es el **riesgo #1 de cronograma** (D2: 14 días). Cruce de tipos R↔pandas.
- **A favor de Python puro (PyEI):** un solo lenguaje (todo el resto ya es Python), UQ **nativa**
  (posteriors), método publicado top-3, sin riesgo de puente.
- **En contra de Python (PyEI):** no es el LP frontera; es bayesiano (supuestos distintos);
  más lento en datasets grandes.

## Decisión (propuesta)

**Opción B — Python puro con PyEI** como motor EI, dado que **D2 (tiempo) es dominante**:
1. Elimina por completo el riesgo `rpy2`/R en Windows.
2. Mantiene el stack en un solo lenguaje y da UQ nativa (posteriors) — coherente con el
   objetivo de "incertidumbre honesta".
3. El **motor parsimonioso** (co-primario, Python trivial) sigue siendo la red de seguridad.
4. PyEI es un método publicado y competitivo; la Compuerta 4 se certifica contra `ei.Datasets`
   con PyEI (no con nslphom).

Se documenta como desviación consciente del "LP frontera": ganamos robustez de cronograma a
cambio de no usar `nslphom` como primario. Si sobra tiempo, se puede **triangular** con
`nslphom` (vía rpy2) o reimplementar `lphom` en Python (scipy/PuLP) como chequeo de robustez.

## Consecuencias

- ➕ Cronograma de Fase 4 sin el cuello de botella de R en Windows.
- ➕ UQ bayesiana nativa (no hace falta el truco de residuos de Romero et al. para PyEI).
- ➖ La certificación (SC-3) se hace sobre PyEI, no sobre el método LP del estado del arte.
- 🔧 Triangulación (`ecolRxC`/`nslphom`) pasa de "primaria" a "opcional si hay tiempo".

## Alternativas descartadas (por ahora)

- **A (rpy2+R):** mejor método, peor riesgo de tiempo. Reconsiderar solo si PyEI falla Compuerta 4.
- **C (reimplementar lphom en Python):** mantiene LP sin R, pero añade dev + certificación propia;
  no cabe en 14 días como ruta crítica.

## Anclaje

Anexo A §2–3 y §7; Rosenman et al. (PyEI); Pavía & Romero 2024 (nslphom). Ruta crítica:
`reportes/estado_crispdm.md`.
