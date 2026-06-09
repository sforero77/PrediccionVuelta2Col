# 01 · Auditoría temática

> **Objetivo:** verificar que el contenido, la narrativa y el mensaje del visor son
> coherentes, honestos y completos — que lo que el lector *entiende* coincide con lo que el
> modelo *realmente dice*. El principio rector del proyecto es **honestidad sobre la
> incertidumbre**; esta auditoría es su guardián.

**Fuentes de verdad:** `README.md`, `docs/limites_publicos.md`, `reportes/conciencia_metodologica.md`, `AGENT.md`.
**Superficie:** copy de `index.html`, `historia.html`, textos de `main.ts` (VISTAS) y `popup.ts`.

> **Estado:** ✅ revisado contra código, datos y reportes. **1 🔴 · 2 🟠 · 3 🟡 · 2 🔵.**
> No apto para publicar tal cual: hay una contradicción numérica visible en el panel y una
> banda que no coincide con el reporte de pronóstico.

---

## A. Mensaje central y veredicto

- [x] El veredicto principal es **"empate técnico"** y aparece de forma prominente (`index.html:71`, `historia.html:166`).
- [~] El punto (~52% De la Espriella) casi nunca aparece sin banda — **pero el "Resumen nacional" de `main.ts:52` muestra "cuota media 56.4%" sin banda y contradiciendo el 52%** (ver H1).
- [x] Se comunica "no se puede llamar con confianza" (`index.html:77`, `historia.html:168`).
- [x] La razón (n=4 balotajes análogos) es visible (`index.html:76`, `historia.html:151`).
- [x] No hay lenguaje de certeza tipo "ganará/será presidente" sin salvedad.
- [x] El favoritismo se enmarca como "margen pequeño y consistente" (`index.html:75`, `historia.html:167`).
- [x] El número nacional se describe como "suelo estructural" (`index.html:92`).

## B. Consistencia de cifras entre superficies

- [x] La cuota ~52% (punto) coincide en panel, historia y `reportes/fase5_6_pronostico.md:26` (52.0%).
- [ ] La banda **[37%, 67%]** es idéntica en las superficies del visor (`index.html:76`, `historia.html:158`, `main.ts:54`) y en docs públicos (`limites_publicos.md:9`, `README.md:18`) — **pero NO coincide con la IC95% del reporte de pronóstico: `fase5_6_pronostico.md:32` dice [37.4% – 63.4%]** (ver H3).
- [~] Resultados 1ª vuelta (Espriella 43.7%, Cepeda 40.9%, Paloma 6.9%, Fajardo 4.3% en `historia.html:75-76`) **no se reproducen exactamente** agregando el GeoJSON (ponderado por votantes: 44.5 / 41.7 / 7.0 / 4.3) — desviación ~0.8pp (ver H5).
- [ ] La abstención "~46% nacional" (`main.ts:19`) **no es el dato nacional**: ponderada por censo es **42.1%**; 46% es la media simple de municipios (ver H2).
- [ ] El resumen dinámico ("gana en N de 1.186") **sí** sugiere ventaja fuerte (765/1.184 = 65% de municipios + "cuota media 56.4%") en tensión con el veredicto de empate, sin explicar municipios ≠ votos (ver H1).
- [x] Fechas correctas y consistentes: 1ª vuelta **31-may** (`historia.html:75`), balotaje **21-jun** (`index.html:67`, `historia.html:66`).
- [x] Nombres de candidatos uniformes ("De la Espriella" / "Cepeda") en todo el visor.

## C. Honestidad metodológica (límites a la vista)

- [x] Se declara que no se usan encuestas (`index.html:92`, `limites_publicos.md:29`).
- [x] Se declara que la sofisticación (EI/geografía) no supera al modelo simple (`index.html:93`, `historia.html:129`).
- [x] Se declara transporte a 2026 con n=1 (`index.html:93`).
- [ ] La abstención se presenta como salida descriptiva **pero el copy la llama "el tercer competidor"** (`main.ts:19`), framing **PROHIBIDO** por `AGENT.md:28` y `docs/anexo_A_fundamento_metodologico.md:59` ("turnout, no competidor") (ver H2).
- [~] El texto coincide con `limites_publicos.md` salvo que el visor **omite** dos límites documentados: "candidato outsider" (límite 4) y "2014 lo fallan todos / cisne" (límite 3). No contradice, pero recorta la honestidad declarada (ver H7).
- [ ] Un claim excede lo respaldado: la banda **[37,67]** no la respalda `fase5_6` (ver H3).

## D. Narrativa del scrollytelling (`historia.html`)

- [x] El arco "dato crudo → pronóstico → incertidumbre" se sostiene (pasos 01→08).
- [x] Cada paso tiene encabezado que describe su contenido real.
- [x] La transferencia se explica como no observada ("Nadie lo observa directamente — el voto es secreto", `historia.html:77`).
- [x] El cierre repite el veredicto honesto, no termina en cifra triunfal (`historia.html:166-171`).
- [~] Historia y explorador cuentan la misma historia salvo la banda (ambos [37,67], pero ambos divergen del reporte) y el matiz n=2 vs n=4 (ver H4).
- [x] Enlaces cruzados historia ↔ explorador presentes y rotulados (`index.html:65`, `historia.html:60/176`).

## E. Terminología y rigor conceptual

- [~] "Inferencia ecológica": en `historia.html:113` se usa bien (estimar transferencia sin ver el voto individual), **pero el subtítulo de `index.html:67` ("inferencia ecológica sobre balotajes históricos") puede leerse como el método del pronóstico 2026**, que en realidad es matriz asumida × R1 (ver H4 y eje 03).
- [x] "Cluster"/"bastión" se explican como regiones aprendidas de datos (`main.ts:16-17`, `historia.html:137`).
- [x] "Cuota" se entiende como % de válidos (`limites_publicos.md:44`; popup "% sobre candidatos").
- [x] No se confunde voto válido con censo en los textos.
- [x] "Empate técnico" se explica (la banda cruza el 50%) en `historia.html:35`-equivalente y popup `lectura`.
- [x] Español-first; anglicismos técnicos aclarados en su primer uso.

## F. Atribución, contexto y completitud

- [x] Crédito a **GeoAI LATAM** presente y consistente (kickers, footer).
- [x] Carácter abierto/reproducible mencionado (`index.html:94`, `historia.html:176`).
- [x] Fuente de datos atribuida (Registraduría / 6 elecciones / balotajes; `historia.html:99-106`).
- [~] Vía para profundizar: hay enlace historia↔mapa, **pero ningún enlace al repo/docs desde la UI** para el detalle metodológico prometido (ver H8).
- [~] Propósito (presentación territorial) claro, **pero falta disclaimer explícito de que NO es resultado oficial de la Registraduría** (ver H6).
- [ ] **Sin disclaimer "no es resultado oficial"** en ninguna de las dos páginas (ver H6).

## G. Riesgos editoriales / reputacionales

- [x] Ningún encuadre lee como endoso partidista; el tono trata a ambos candidatos simétricamente.
- [x] Rojo/azul = identidad de candidato, no bueno/malo (consistente; ver eje 05).
- [~] Tono analítico **salvo** "tercer competidor" para abstención, que es editorializante y prohibido (H2).
- [x] La expectativa está gestionada por la banda ancha declarada (si el modelo falla, el texto ya lo cubrió).

---

## Hallazgos

| # | Sev | Ubicación (archivo:línea) | Hallazgo | Recomendación |
|---|-----|---------------------------|----------|---------------|
| 1 | 🔴 | `main.ts:50-53` (Resumen nacional) | El panel muestra **"cuota media 56.4%"** (media **simple** de municipios) junto al veredicto **"~52%"** y "[37,67]". 56.4% ≠ 52%: el promedio simple sobreponderemos municipios rurales pro-Espriella. El lector ve 56.4% y percibe ventaja clara, **contradiciendo el "empate técnico"**. La ponderada por votantes es 52.6% (≈ el punto). | Mostrar la cuota **ponderada por votantes** (≈52.6%), o etiquetarla explícitamente "promedio de municipios (no ponderado) — el nacional es ~52%". Nunca exhibir 56.4% como cifra nacional sin banda. |
| 2 | 🟠 | `main.ts:19` | El copy llama a la abstención **"el tercer competidor"** — framing **PROHIBIDO** por `AGENT.md:28` y `anexo_A:59` ("abstención: turnout, no competidor"). Además "~46% nacional" es la media simple; el nacional ponderado por censo es **42.1%**. | Reescribir: "salida descriptiva de participación/legitimidad", quitar "tercer competidor". Corregir el número a ~42% (nacional) o aclarar que 46% es promedio municipal. |
| 3 | 🟠 | `index.html:76`, `historia.html:156-158`, `main.ts:54` | La banda pública **[37%, 67%]** no coincide con la IC95% del reporte de pronóstico desplegado (`fase5_6_pronostico.md:32`: **[37.4 – 63.4]**, mediana 50.2). [37,67] = 52±15 simétrica al punto, no la IC del CV. Es consistente con `limites_publicos.md`/`README.md` pero **ninguno cuadra con el cómputo de `fase5_6`**. (Errra hacia más ancha = conservadora, no engaña a la baja, pero no es trazable.) | Reconciliar a la banda del motor desplegado (parsimonioso CV [37,63], o t-Student n=4 [31,71] si se quiere la honesta más ancha) y propagar el mismo valor a web + `limites_publicos.md` + `README.md`. |
| 4 | 🟡 | `historia.html:113-114` vs `:151`; `index.html:67` | Tensión n: paso 04 dice matriz EI "(2018, 2022)" (2 balotajes, set de calibración) y paso 07/popup dicen "4 balotajes análogos". Ambos son correctos (calibración n=2 vs banda n=4) pero **sin aclararlo confunde**; el subtítulo de index sugiere que el pronóstico 2026 es EI. | Aclarar en una línea: "la matriz se calibra con los 2 balotajes donde se observan ambas rondas; la incertidumbre se mide sobre los 4 análogos". Cambiar subtítulo de index a "matriz histórica aplicada a la 1ª vuelta de 2026". |
| 5 | 🟡 | `historia.html:75-76` | Los resultados 1ª vuelta del copy (43.7/40.9/6.9/4.3) **no se reproducen exactamente** desde el GeoJSON servido (ponderado: 44.5/41.7/7.0/4.3; desviación ~0.8pp en los dos finalistas). Probablemente son los oficiales nacionales y la diferencia es la base de ponderación/exterior. | Documentar de dónde salen las cifras R1 del copy (oficial nacional) y verificar que no contradigan el dato que alimenta el popup. |
| 6 | 🟡 | `index.html`, `historia.html` (ambas) | **No hay disclaimer** de que el visor NO es resultado oficial de la Registraduría (audit 01-F lo exige; riesgo reputacional en víspera electoral). | Añadir una línea fija: "Pronóstico estadístico independiente de GeoAI LATAM. No es resultado oficial de la Registraduría." |
| 7 | 🔵 | `index.html:91-95` | El bloque "Límites" del visor recorta a 3 los 6 límites de `limites_publicos.md` (omite "outsider" y "cisne 2014"). No contradice pero deja fuera riesgos relevantes. | Añadir el riesgo "candidato outsider" (la transferencia histórica de la derecha puede no aplicar) en una línea. |
| 8 | 🔵 | `index.html`, `historia.html` | Se promete profundidad ("código abierto · reproducible") pero **no hay enlace al repo/docs** desde la UI. | Enlazar el repositorio GitHub y `docs/limites_publicos.md` desde el footer/panel. |

**Resumen del eje:** narrativa sólida y honesta en intención, pero con **una contradicción numérica visible** (56.4% vs 52% en el panel), un **framing prohibido** ("tercer competidor") y una **banda no trazable al reporte** ([37,67] vs [37,63]). H1–H3 deben corregirse antes de publicar.
