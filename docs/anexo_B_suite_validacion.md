# Anexo B — Suite de validación (QA por fase)
## Validaciones-compuerta del proyecto, ancladas al estado del arte

| | |
|---|---|
| **Proyecto** | Pronóstico balotaje presidencial Colombia 2026 |
| **Rol** | Anexo de la Fase 1: especificación de QA replicando el protocolo del campo |
| **Versión** | 1.0 |

---

## Principio rector

Como el voto es secreto, **no se puede validar sobre el dato objetivo**: la disciplina valida el *método* donde la verdad se conoce (conjuntos con verdad de terreno, reales o simulados) y luego lo aplica. Por eso las validaciones duras viven en **Fases 2 (datos) y 4 (modelado/calibración)**; el pronóstico hereda esa confianza más una banda de transporte que es genuinamente **n=1**.

**Asimetría central a declarar:** todo lo que se valida con rigor es la **calibración**; lo que no se puede validar es el **transporte**. El campo valida post-hoc (ambas rondas conocidas) — por eso tiene benchmarks, cobertura y diagnósticos. El salto pre-hoc (transportar a 2026) no tiene protocolo de validación establecido. No es defecto a tapar; es la naturaleza del problema, y va declarado.

---

## Fase 2 — Comprensión de los datos (capa-datos)

| Validación | Criterio de aprobación | Herramienta | Anclaje |
|-----------|------------------------|-------------|---------|
| Reconciliación de totales vs. oficiales | suma municipal = total depto = total nacional publicado (tolerancia 0) | `pandas` groupby/assert | — |
| Finalidad del snapshot | `mdhm` corresponde al preconteo final, no a T-0 (todo en ceros) | chequeo de timestamp del JSON | — |
| Cobertura del join geometría↔resultados | sin `left_only` inesperado; consulados marcados como `right_only` | merge `indicator=True` | — |
| Integridad de códigos y parseo | ceros a la izquierda preservados (string); coma decimal a float sin pérdida | — | convención del proyecto |
| Entradas/salidas del censo entre rondas | nuevos electores y bajas estimados por unidad | — | Romero et al. 2020 (entries/exits) |

**Compuerta 2:** si los totales no reconcilian o el snapshot no es final, **no se avanza** — se vuelve a la ingesta.

---

## Fase 3 — Preparación de los datos

| Validación | Criterio de aprobación | Anclaje |
|-----------|------------------------|---------|
| Crosswalk validado contra conteos oficiales | nº de municipios por año = oficial; sin huérfanos en el mapeo | — |
| Consistencia y completitud de márgenes | por unidad, márgenes R1 y R2 cuadran y están completos (IPF si hace falta) | práctica estándar EI |
| Convención "Others" uniforme | mismo umbral (~3%) en todas las elecciones; dimensiones R×C consistentes | Klima et al.; Pavía |
| Reproducibilidad | el dataset se regenera con un comando desde el crudo | — |

**Compuerta 3:** consistencia/completitud de márgenes verificada por unidad.

---

## Fase 4 — Modelado (capa-método, la más exigente)

| Validación | Criterio de aprobación | Anclaje |
|-----------|------------------------|---------|
| Reproducir el benchmark de verdad conocida con **tu** pipeline | errores sobre `ei.Datasets` ≈ a los publicados | Pavía 2022; comparativa de paquetes 2025 |
| Diagnósticos de supuestos (homogeneidad) | condiciones de homogeneidad revisadas y reportadas por elección | King 1997; Romero et al. 2020 |
| Bondad de ajuste interna | matriz × márgenes R1 recupera R2 observado por unidad | — |
| Chequeo de estimaciones extremas | proporción de celdas en 0/1 dentro de lo esperado (`nslphom` corrige el sesgo extremo) | Pavía & Romero 2024 |
| Análisis de sensibilidad | resultados estables ante umbral "Others", pesos de `lp_apriori` y ponderación por analogía | simulación extensa (Pavía & Romero) |

**Compuerta 4:** si el pipeline no reproduce los errores publicados o fallan los diagnósticos de supuestos, la calibración no es confiable — **no se transporta nada**.

---

## Fase 5 — Evaluación

| Validación | Criterio de aprobación | Anclaje |
|-----------|------------------------|---------|
| Comparación EI-transporte vs. parsimonioso | se despliega el motor de menor error real en 2022; **el empate favorece al parsimonioso** | parsimonia ≈ sofisticación (128 elecciones) |
| Cobertura de intervalos | intervalos del 95% contienen la verdad ≈95% en casos conocidos | Plescia & De Sio 2018 |
| CV espacial = solo calibración | el block CV **no** se reporta como validación del transporte (que es n=1) | — |
| Revisión vs. criterios de Fase 1 | se cumplen SC-1 a SC-4; límites cuantificados | — |

**Compuerta 5:** decisión go/no-go de publicar. Si ningún motor bate al parsimonioso ni alcanza la cobertura, se despliega solo el parsimonioso con su banda — y eso es un resultado válido.

---

## Fase 6 — Despliegue

| Validación | Criterio de aprobación |
|-----------|------------------------|
| Renormalización a votos válidos | P(victoria) se evalúa sobre válidos (50%+1), no sobre padrón |
| Coherencia entre niveles de agregación | las simulaciones suman coherentemente municipio→depto→nación |
| Reproducibilidad de extremo a extremo | todo el flujo corre desde el crudo con un comando y semilla fija |
| Incertidumbre visible en el producto | el entregable muestra bandas, no un punto; límites declarados a la vista |

---

## Resumen de la lógica

1. **Datos primero (Fases 2–3):** el verdadero cuello de botella; un error aquí contamina todo en silencio.
2. **Método certificado (Fase 4):** reproducir el benchmark del campo con tu propio pipeline antes de confiar en cualquier matriz.
3. **El backtest decide (Fase 5):** EI-transporte solo se publica si le gana al parsimonioso; el empate va al simple.
4. **Honestidad estructural (Fase 6):** distribución, no número; límites a la vista; transporte declarado como n=1.
