# 01 · Auditoría temática · Ronda 2 (post-fix)

> **Objetivo:** verificar que el contenido, la narrativa y el mensaje del visor son coherentes,
> honestos y completos — que lo que el lector *entiende* coincide con lo que el modelo *dice*.
> Foco de esta ronda: que los fixes de cifras/copy se sostengan y no haya regresiones.

**Fuentes de verdad:** `README.md`, `docs/limites_publicos.md`, `reportes/fase5_6_pronostico.md`, `AGENT.md`.
**Superficie:** copy de `index.html`, `historia.html`, textos de `main.ts` (VISTAS) y `popup.ts`.

> **Estado R2:** ✅ revisado contra código, datos y reportes + **verificado en navegador**.
> **0 🔴 · 0 🟠 · 2 🟡 · 1 🔵.** Todos los bloqueantes de la ronda 1 están **cerrados**. Solo
> quedan pendientes editoriales menores (URL del repo, fuente de las cifras de 1ª vuelta).

---

## A. Mensaje central y veredicto

- [x] El veredicto principal es **"empate técnico"** y aparece prominente (`index.html:86`, `historia.html:174`).
- [x] El punto **50.2%** siempre va con su banda **[37%, 63%]** (`index.html:89-92`, verificado en vivo en el panel).
- [x] Aparece **P(victoria) 51% / 49%** (`index.html:91`, `historia.html:175`).
- [x] Se comunica "no se puede llamar con confianza" (`index.html:92-93`).
- [x] La razón (n=4 balotajes análogos) es visible (`index.html:92`, `historia.html:159`).
- [x] Sin lenguaje de certeza sin salvedad de banda.
- [x] El favoritismo se enmarca como "margen mínimo" (`index.html:90`, `historia.html:175`).
- [x] El número nacional se describe como "suelo estructural" (`index.html:108`).

## B. Consistencia de cifras entre superficies

- [x] **50.2%** idéntico en panel, historia (paso 08) y docs (`limites_publicos.md:7`, `web/README.md:36`). Rastreable a `fase5_6_pronostico.md:27,32`.
- [x] Banda **[37%, 63%]** idéntica en todas las superficies; **0 restos de `[37,67]`** (grep limpio en web/docs).
- [x] El "Resumen nacional" ya **no** muestra el promedio simple; usa la mediana 50.2% (`main.ts:51-57`).
- [x] Incluye el caveat **"ganar municipios ≠ ganar votos"** (`main.ts:55`); verificado en vivo: "728 de 1121".
- [~] Resultados de 1ª vuelta (43.7 / 40.9 / 6.9 / 4.3, `historia.html:75`) plausiblemente oficiales, pero **el GeoJSON ponderado da 44.5 / 41.7 / 7.0 / 4.3** (~0.8pp); falta declarar la fuente (ver H1).
- [x] Abstención **~42% nacional, ponderada por censo** (`main.ts:22`) — corregido el "~46%".
- [x] Fechas correctas: 1ª vuelta **31-may** (`historia.html:75`), balotaje **21-jun** (`index.html:82`).
- [x] Nombres de candidatos uniformes en todo el visor.

## C. Honestidad metodológica (límites a la vista)

- [x] Se declara que no se usan encuestas (`index.html:108`).
- [x] Se declara que la sofisticación no supera al modelo simple (`index.html:109`, `historia.html:137`).
- [x] Se declara transporte a 2026 con n=1 (`index.html:109`).
- [x] La abstención es ahora "salida descriptiva de participación… no compite por el triunfo" (`main.ts:22`) — **sin "tercer competidor"**. Verificado contra `AGENT.md:28`.
- [x] El bloque de límites incluye **outsider** y **2014** (`index.html:110-111`).
- [x] **Disclaimer "no es resultado oficial de la Registraduría"** en ambas páginas (`index.html:112-113`, `historia.html:184`).
- [x] Ningún claim excede lo que `reportes/` respalda (banda, P, mediana reconciliadas a `fase5_6`).

## D. Narrativa del scrollytelling (`historia.html`)

- [x] El arco "dato crudo → pronóstico → incertidumbre" se sostiene (pasos 01→08).
- [x] Cada paso tiene encabezado que describe su contenido real.
- [x] La transferencia se explica como no observada ("el voto es secreto", `historia.html:77`).
- [x] El paso 04 ahora aclara **calibración (2 balotajes) vs incertidumbre (4 análogos)** (`historia.html:120-122`) — corregido.
- [x] El backtest se describe como **empate (MAE 0.063 vs 0.066, dentro del margen)** (`historia.html:137`) — sin "p>0.3".
- [x] El cierre repite 50.2% con su salvedad (`historia.html:173-177`).
- [x] Historia y explorador cuentan la misma historia (mismas cifras).

## E. Terminología y rigor conceptual

- [x] El subtítulo describe el método 2026 como **"matriz de transferencia histórica aplicada a la 1ª vuelta de 2026"** (`index.html:82`) — corregido.
- [x] "Inferencia ecológica" se reserva para la calibración (`historia.html:119`, `web/README.md:34` lo aclara explícitamente).
- [x] "Cluster"/"bastión" se explican (`main.ts:20`, `historia.html:146`).
- [x] "Cuota" se entiende como % de válidos.
- [x] No se confunde voto válido con censo.
- [x] "Empate técnico" se explica (la banda cruza el 50%) en el popup y la historia.

## F. Atribución, contexto y completitud

- [x] Crédito a **GeoAI LATAM** presente y consistente.
- [x] Carácter abierto/reproducible mencionado (`index.html:114`).
- [~] Fuente de datos atribuida en historia (`:99-106`); falta enlace directo a la Registraduría.
- [~] Hay enlaces a repo y metodología (`index.html:115-116`), **pero la URL del repo es una conjetura** (`github.com/GeoAI-LATAM/...`, sin remoto git configurado — confirmado en `fase7_visualizacion.md`) (ver H2).
- [x] El propósito (presentación territorial, no portal oficial) queda claro con el disclaimer.

## G. Riesgos editoriales / reputacionales

- [x] Ningún encuadre se lee como endoso partidista; trato simétrico a ambos candidatos.
- [x] Rojo/azul = identidad de candidato, no bueno/malo.
- [x] Tono analítico, no especulativo ni alarmista.
- [x] La expectativa está gestionada por la banda ancha declarada.

---

## Hallazgos

| # | Sev | Ubicación (archivo:línea) | Hallazgo | Recomendación |
|---|-----|---------------------------|----------|---------------|
| 1 | 🟡 | `historia.html:75,124` | Cifras citadas sin fuente verificable: (a) 1ª vuelta 43.7/40.9/6.9/4.3 no se reproducen exactamente del GeoJSON (ponderado 44.5/41.7…, ~0.8pp); (b) endosos "Fico→Hernández 90%", "Vargas Lleras→Santos 69%" no se localizan con esas cifras exactas en `reportes/` (sí la dirección, en `fase4.md`). | Citar la fuente oficial de los resultados de 1ª vuelta y anclar los porcentajes de endoso a un reporte/celda concreta. |
| 2 | 🟡 | `index.html:115` | El enlace "repositorio" usa una URL **conjeturada** (`github.com/GeoAI-LATAM/PrediccionVuelta2Col`); no hay remoto git. Un enlace roto en producción daña la credibilidad de "código abierto". | Confirmar/!reemplazar la URL real del repo antes de publicar, o quitar el enlace si aún es privado. |
| 3 | 🔵 | `historia.html:104,111` | "seis elecciones" + "10/10 reconciliadas": el "10" (rondas R1/R2) no se explica frente a "6 elecciones". | Aclarar "10 rondas de 6 elecciones" en una palabra. |

**Resumen del eje:** **aprobado.** Los 3 bloqueantes temáticos de la ronda 1 (contradicción 56.4% vs 52%, banda [37,67], "tercer competidor") están corregidos y verificados en el panel en vivo. Solo restan dos pendientes editoriales menores (fuente de cifras, URL del repo).
