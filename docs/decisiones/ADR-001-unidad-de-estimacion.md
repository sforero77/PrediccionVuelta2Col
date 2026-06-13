# ADR-001 — Unidad de estimación: municipio (no H3, no puesto en ruta crítica)

| | |
|---|---|
| **Estado** | 🟡 PROPUESTA — pendiente de confirmación conjunta |
| **Fecha** | 2026-06-07 |
| **Contexto** | Fase 2, decisión de granularidad de datos |

## Contexto y problema

La Registraduría entrega resultados en **dos granularidades**: algunos como **puntos**
(puesto de votación, geolocalizado) y otros como **conteo municipal** (polígono).
El proyecto previo experimentó con una grilla **H3** para armonizarlas. Surge la
pregunta: ¿cuál es la unidad sobre la que corre la inferencia ecológica (EI)?

## Fuerzas en tensión

- La EI estima la matriz R×C donde se observan **ambos márgenes (R1 y R2) en la misma
  unidad** (Anexo A §1). La unidad debe: (a) reportarse oficialmente con totales
  reconciliables, (b) ser **estable entre rondas y entre años**, (c) tener crosswalk validable.
- Granularidad más fina → más variación en márgenes → cotas más estrechas en la matriz
  (atractivo estadístico del puesto).
- Pero el AGENT.md ya cerró: **"nivel mesa/puesto en la ruta crítica" está PROHIBIDO**
  (sobreajusta el transporte → proyecto posterior).

## Decisión (propuesta)

1. **Unidad de estimación EI = municipio.** Única que cumple (a)(b)(c). Es donde los
   totales reconcilian con lo oficial en 2018/2022/2026 y donde el crosswalk es manejable.
2. **H3 = capa de DISPLAY (Fase 6), no de estimación.** Resuelve la armonización
   puntos↔polígono para *mostrar*, no para *estimar*. Usarla como unidad de la matriz
   introduciría **MAUP** (la resolución H3 cambiaría la matriz) y exigiría desagregar
   conteos municipales arbitrariamente.
3. **Puesto de votación (puntos) = se ingiere donde exista, fuera de la ruta crítica.**
   Insumo de la capa H3 y del proyecto v2; opcionalmente, chequeo de robustez. No entra
   a la matriz porque el puesto no es estable entre rondas/años.

## Consecuencias

- ➕ Respeta el estado del arte (EI sobre unidad reconciliable) y las decisiones cerradas.
- ➕ Aprovecha el trabajo H3 previo donde de verdad rinde (visualización).
- ➖ Renunciamos a la variación intra-municipal en la calibración (aceptado: va a v2).
- 🔧 Implicación de datos: el ingest histórico se construye **a nivel municipio**; la
  ingesta de puntos de puesto es un módulo aparte y opcional.

## Anclaje bibliográfico

Anexo A §1 (EI corre solo en calibración, ambos márgenes observados); AGENT.md §3
(PROHIBIDO: nivel mesa en ruta crítica); MAUP (Openshaw 1984).
