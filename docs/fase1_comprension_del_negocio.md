# Fase 1 — Comprensión del Negocio (CRISP-DM)
## Pronóstico del balotaje presidencial Colombia 2026

| | |
|---|---|
| **Proyecto** | Pronóstico territorial de la segunda vuelta presidencial 2026 |
| **Fase** | 1 — Comprensión del Negocio (Business Understanding) |
| **Versión** | 1.0 — decisiones cerradas |
| **Estado** | Sellada; compuerta 1 superada |
| **Documentos asociados** | Anexo A (fundamento metodológico y bibliografía) · Anexo B (suite de validación) · Plan CRISP-DM por fases |

> **Regla del proyecto:** sin pasar la compuerta de una fase, no se avanza a la siguiente. CRISP-DM es iterativo a propósito.

---

## 1. Antecedentes

El 31 de mayo de 2026 se realizó la primera vuelta presidencial. Pasan a segunda vuelta (21 de junio de 2026) **Abelardo De la Espriella** (derecha/ultraderecha *outsider*) e **Iván Cepeda** (izquierda, linaje del Pacto Histórico).

Ya existen, de trabajo previo:
- Un pipeline de ingesta de resultados municipales de la Registraduría (R1 2026) y un modelo de datos en esquema estrella.
- Datos presidenciales históricos parcialmente disponibles (2018/2022), parte en una GDB con trabajo H3.

La pregunta de negocio es si, con esos insumos más balotajes históricos, se puede producir un **pronóstico de la segunda vuelta con geografía fina e incertidumbre honesta**, replicando el protocolo metodológico de inferencia ecológica consolidado en la literatura (no inventando método).

**Naturaleza del problema:** esto **no** es un pronóstico estructural por covariables ni una serie temporal. Es un problema de **transferencia de votos entre rondas**: estimar cómo se reparten los votos de los candidatos eliminados. Ver Anexo A.

---

## 2. Objetivos de negocio

Publicar, **antes del 21 de junio** y para la comunidad (**GeoAI LATAM**), un pronóstico territorial del balotaje **abierto, reproducible y con incertidumbre explícita**: un caso colombiano cuantitativo inédito que tiende el puente entre herramientas open-source y comerciales, en español.

La **transparencia metodológica es, además, la cobertura reputacional**: se publica el cómo (método) y el cuánto-no-sabemos (incertidumbre y límites), no solo un número.

---

## 3. Criterios de éxito de negocio

El éxito es **dual** y así fue decidido (D3):

1. **Rigor reproducible:** un pronóstico riguroso, abierto y reproducible de extremo a extremo por un tercero, con incertidumbre honesta.
2. **Acierto:** que el pronóstico resulte acertado el 21 de junio (ganador y, deseablemente, márgenes dentro de banda).

Ambos cuentan. Criterios concretos:
- Repo abierto, español-first, reproducible por terceros.
- Método e incertidumbre publicados.
- Aporte a la comunidad: caso colombiano cuantitativo inédito.
- Acierto del resultado real.

> **Nota honesta, registrada por decisión propia (no por descuido).** Con n=1 de validación del transporte y sin encuestas, atar el éxito al acierto es una **apuesta genuina**. El riesgo reputacional se **asume de forma deliberada e informada**. Esta nota existe para que quede constancia de que fue una elección consciente.

---

## 4. Objetivos analíticos (data mining goals)

Para cada unidad territorial (**municipio**, con agregación a **departamento** y **nación**), estimar la **distribución** (no el punto) de:

- Cuota de R2 de cada candidato **sobre votos válidos**.
- Probabilidad de victoria de cada candidato (nacional).
- Margen esperado con banda de incertidumbre, por nivel.

**Arquitectura analítica:** dos motores en paralelo —
- **Motor parsimonioso:** cuotas de R1 → R2 (modelo simple, co-primario por evidencia).
- **Motor EI-transporte:** matriz de transferencia histórica (estimada por inferencia ecológica) transportada a 2026.

El **backtest decide cuál se despliega**; el empate favorece al parsimonioso (más simple).

Salida descriptiva **separada** (no parte de la predicción del ganador): mapa de abstención/legitimidad.

---

## 5. Criterios de éxito analíticos (medibles, fijados por adelantado)

| ID | Criterio | Aprobación |
|----|----------|------------|
| **SC-1** | Superar al baseline parsimonioso (primario) | En el backtest (calibrar 2018 → predecir R2 2022 por municipio), MAE de cuota R2 del EI-transporte **estrictamente menor** que el parsimonioso: `MAE_EI < MAE_parsimonioso − ε`. Empate dentro de ε → se despliega el parsimonioso. |
| **SC-2** | Incertidumbre bien calibrada | Cobertura empírica del intervalo del 95% **entre 90% y 98%** sobre casos de verdad conocida. |
| **SC-3** | Implementación certificada | El pipeline reproduce los errores publicados de los métodos sobre `ei.Datasets` dentro de tolerancia razonable. |
| **SC-4** | Acierto del ganador (elevado a primario de negocio por D3) | Acertar el ganador nacional en el backtest 2022 y el 21-jun. Analíticamente sigue siendo evidencia débil (n=1); por decisión de negocio cuenta como éxito, con el riesgo asumido. |

---

## 6. Evaluación de la situación

### Recursos
- Pipeline de ingesta Registraduría 2026 + modelo estrella ya existentes.
- Datos presidenciales 2018/2022 (parte en GDB H3).
- Stack: Python + R (`lphom`/`ecolRxC`/`eiPack`), ArcGIS Pro, geopandas. Ver Anexo A para la decisión de puente R↔Python.

### Supuestos
- El preconteo (snapshot `ACT`) es representativo del resultado final.
- Los bloques ideológicos son una abstracción razonable (se modelan bloques, no partidos).
- Los endosos entre rondas son codificables con rúbrica explícita.

### Restricciones
- **Tiempo (duro, dominante):** publicación pre-evento → ~16 días al 21-jun.
- **Sin encuestas:** no se captura el shock de campaña.
- **Tooling:** la frontera del método es R → decisión de puente `rpy2` vs. PyEI (Anexo A).
- **Datos análogos escasos:** 2 balotajes limpios (2018, 2022); 2010/2014 requieren rescate de formatos viejos.

### Terminología
- **R1 / R2:** primera / segunda vuelta.
- **EI:** inferencia ecológica (ecological inference).
- **Matriz de transferencia:** tabla R×C con la proporción de votantes de cada opción de R1 que va a cada opción de R2 (incluida abstención).
- **Transporte:** llevar una matriz histórica a la elección objetivo, ajustándola.
- **Calibración:** estimar la matriz en una elección donde se observan ambas rondas.

---

## 7. Conflicto de alcance (D2 × D4) y resolución

Sumar 2010/2014 (D4, más robustez) **compite con el plazo de 16 días** (D2, publicar pre-evento). Los balotajes 2010/2014 viven en formatos viejos (Excel/PDF, posiblemente escaneados) y exigen rescate, un crosswalk hacia atrás y más reconciliación.

**Resolución adoptada — escalonar:**
- **Ruta crítica:** 2018 + 2022 (limpios) para **garantizar la publicación pre-evento**.
- **Pista paralela:** 2010/2014 se incorpora **solo si pasa la compuerta de datos a tiempo**; si no, queda como mejora v2 / insumo del proyecto posterior de transferencia.

Esto honra D4 sin sacrificar D2.

---

## 8. Límites declarados (al frente, no escondidos)

1. **Coyuntura:** el modelo da el *suelo estructural*; el shock de las tres semanas (debates, escándalos, momentum) va como **banda ancha** de incertidumbre.
2. **Supuesto de transporte:** la matriz histórica puede no aplicar a un candidato atípico (De la Espriella como ultraderecha *outsider*; Cepeda no hereda automáticamente toda la coalición de Petro).
3. **Falacia ecológica:** se modela comportamiento agregado, no individual; la EI la mitiga, no la elimina.
4. **Parsimonia:** la literatura sugiere que la sofisticación puede **no** mejorar al modelo simple — por eso el empate lo favorece, y que la transferencia no añada valor también es un resultado publicable.

---

## 9. Riesgos y contingencias

| Riesgo | Contingencia (bucle CRISP-DM) |
|--------|-------------------------------|
| **R1** · El transporte no bate la parsimonia | Desplegar el parsimonioso; documentar el hallazgo (también es resultado). |
| **R2** · Datos 2018/2022 no reconcilian / crosswalk problemático | Sprint de datos primero (Fases 2–3); no avanzar a modelado hasta pasar compuertas. |
| **R3** · Tiempo insuficiente para pre-evento | Recortar a 2018+2022 (escalonar D4); si aún así no alcanza, entregar piloto de calibración validado y publicar apenas listo. |
| **R4** · Falla el diagnóstico de homogeneidad | Reportarlo y ampliar la banda; no forzar la estimación. |
| **R5** · Reputacional (público, pre-evento, riesgo asumido) | Cobertura por transparencia: publicar método + incertidumbre + límites a la vista, de modo que el trabajo se sostenga aunque el punto falle. |

---

## 10. Decisiones cerradas

| | Decisión | Implicación |
|---|----------|-------------|
| **D1** | Propósito = **GeoAI LATAM (público)** | Repo abierto, español-first; transparencia como valor y cobertura. |
| **D2** | Tiempo = **publicar antes del 21-jun** | Pronóstico pre-evento; riesgo reputacional asumido. |
| **D3** | Éxito = **dual (rigor + acierto)** | Cuentan ambos; el acierto se persigue sabiendo que es apuesta (n=1). |
| **D4** | Datos = **2010/2014 sí, escalonados** | Ruta crítica con 2018+2022; 2010/2014 condicionado a la compuerta de datos. |

---

## 11. Plan de proyecto y evaluación de técnicas

- **Plan por fases:** ver el documento *Plan CRISP-DM por fases* (Fases 0–6 con requerimientos, actividades, validaciones-compuerta y salidas).
- **Evaluación inicial de herramientas y técnicas:** ver **Anexo A**. Resumen: motor primario = inferencia ecológica familia LP (`nslphom`), co-primario = modelo parsimonioso; triangulación con `ecolRxC` y `ei.MD.bayes`; UQ por residuos + simulación Monte Carlo; endosos vía `lp_apriori`. Deep learning y series temporales descartados con respaldo bibliográfico.
- **Suite de validación:** ver **Anexo B** (validaciones por fase, ancladas al estado del arte).

---

## 12. Definición de "Fase 1 terminada" (compuerta 1)

La Fase 1 se considera cerrada porque:
- [x] Objetivo de negocio definido y propósito fijado (D1).
- [x] Criterios de éxito **medibles** fijados por adelantado (SC-1 a SC-4).
- [x] Restricciones y límites declarados por escrito.
- [x] Riesgos con contingencias atadas a los bucles del proceso.
- [x] Decisiones D1–D4 cerradas, incluido el escalonamiento de datos.
- [x] Riesgo reputacional asumido de forma explícita y registrada.

**Siguiente:** Fase 2 — Comprensión de los Datos (sprint de datos; el verdadero cuello de botella).
