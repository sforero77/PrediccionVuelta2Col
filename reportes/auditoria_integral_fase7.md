# Auditoría integral — Visor Balotaje 2026 (Fase 7)

> **Fecha:** 2026-06-13 · **Objeto:** visor público desplegado en
> <https://prediccion-vuelta2-col.vercel.app/> (+ `/historia.html`) · **Sello:** GeoAI LATAM
> **Elección:** 2ª vuelta presidencial 2026 — De la Espriella vs. Cepeda — **21-jun-2026 (en 8 días)**.

## Método

Auditoría multi-agente adversarial (orquestación *ultracode*): un agente *finder* por
dimensión sobre código + datos + sitio en vivo, seguido de un verificador adversarial por
hallazgo encargado de **refutarlo** (confirmar la cita `archivo:línea`, que el problema sea
real y vigente, que no sea falso positivo ni un fix ya aplicado, y reajustar la severidad).
Solo sobreviven los hallazgos que pasan la verificación.

- **Corrida 1 (12 dimensiones, 49 agentes):** 31 hallazgos brutos → **25 confirmados**, 6 descartados.
  Cobertura efectiva: **7 de 12 dimensiones**. Las 5 restantes
  (estadística, UX, cartografía/color, accesibilidad, arquitectura/código) cayeron por
  *rate-limit* del proveedor a media corrida.
- **Corrida 2 (5 dimensiones faltantes, 51 agentes):** workflow enfocado de burst bajo →
  46 hallazgos brutos, **45 confirmados**, 1 descartado.

**Total combinado: 70 hallazgos confirmados** sobre las 12 dimensiones (7 descartados por la
verificación). Las 5 dimensiones de la corrida 2 resultaron **menos sanas** que las 7 primeras.

## Resumen ejecutivo

**0 hallazgos críticos.** El visor es sólido: carga en producción, las cifras públicas son
*reproducibles* y los datos en R2 íntegros. Pero la profundización en las 5 dimensiones de la
corrida 2 destapó que el rigor declarado **no se propaga uniformemente**: la inferencia
estadística tiene huecos de transparencia, la accesibilidad incumple varios criterios WCAG, y el
código arrastra deuda real. Ninguno invalida el mensaje de "empate técnico", pero **siete son
`mayor`**.

| Severidad (ajustada por el verificador) | N | Foco |
|---|---|---|
| 🔴 Crítico | 0 | — |
| 🟠 Mayor | **7** | reproducibilidad del 50.2%, validez de bandas municipales, robustez de `/historia`, repo 404, mezcla de motores, banda Normal vs t, puestos sin comprimir |
| 🟡 Menor | **44** | las 12 dimensiones |
| 🔵 Mejora | **19** | housekeeping, optimización, deuda técnica/documental |
| **Total confirmado** | **70** | 12 de 12 dimensiones |

### Los 7 `mayor` (acción recomendada antes de publicar)

1. **`E1` — el 50.2% no es auditable de punta a punta.** Tres documentos dan cifras de sesgo/std
   irreconciliables (+0.8 / −1.8 / +1.8 pp); el reporte imprime "−1.8 pp" pero el código resta
   **+1.8 pp**. El número es reproducible desde el código, pero su procedencia documentada no.
2. **`E3` — las bandas municipales no son intervalos válidos.** El Monte Carlo descarta su propia
   mediana y trasplanta los semi-anchos sobre un punto de **otro motor** (clusters), descentrando
   el intervalo. En **36+ municipios la etiqueta de competitividad del popup se voltea** (un
   "incierto/cruza 50" del MC se muestra como "con ventaja").
3. **`AR1` — `/historia` no tiene `try/catch`** (a diferencia de `index`): si R2/WASM falla, la
   página queda con el mapa en blanco, sin scrolly y **sin mensaje de error**.
4. **`T1` — el repo "código abierto" devuelve 404.** El footer apoya su credibilidad en un
   enlace muerto. *(Solo el dueño puede hacerlo público.)*
5. **`M1` — el mapa y el veredicto usan motores distintos** (clusters ~60% vs parsimonioso 50.2%)
   y el `README` afirma **falsamente** que el campo del mapa es del motor parsimonioso.
6. **`M2` — la banda publicada es Normal `[37,63]`** pese a que la auditoría interna del propio
   repo declara la `t(3)` `[31,71]` como "lo honesto", sin decisión registrada.
7. **`R2` — `puestos_2026.geojson` (2.29 MB) se sirve sin compresión** (gzip lo bajaría ~88%).

> **Nota transversal sobre "incertidumbre" (E2, E3, E4, C5, AR7):** varios hallazgos convergen en
> el mismo punto — el sitio comunica **más certeza de la que el modelo admite**. El "P 51% vs 49%"
> es ruido con n=4 (z=0.03); el choropleth pinta colores sólidos donde el 98% de la clase
> "De la Espriella 52-58%" tiene banda que cruza 50; y las bandas municipales salen de un motor
> heurístico (endosos, ×1.8 outsider) que el motor del veredicto nacional rechaza por diseño. El
> encuadre dominante ("empate técnico", banda ancha) es honesto, pero el detalle lo erosiona.

---

## Estado de implementación (2026-06-13)

Tras la decisión del equipo (**adoptar banda t(3)** + **arreglar todo, incluidas cifras**), se aplicó:

**✅ Resuelto y verificado (build verde, `tsc`+`vite` OK):**
- **Banda t(3)** (M2/AF1): `transporte_relativo.py` muestrea `standard_t(3)`; `resumen.json`
  regenerado → **[29.3, 72.1]**, P 51%. Propagado a front (`index`/`historia`/`main.ts` fallback),
  `og.svg`, `README`, `AGENT.md`, `limites_publicos`, `fase5_6`. **ADR-003** documenta la decisión.
- **E1**: signo del sesgo aclarado (+1.8pp se RESTA), vector OOS real reconciliado en `fase5_6`.
- **E2**: P se presenta como "≈50/50 (volado, n=4)" en index/historia/resumen/og.
- **M1**: `README` corregido (el choropleth usa motor de clusters; declara la diferencia de motores).
- **E4/E5/E6/AR6**: `montecarlo.py` sin doble conteo de spread; `BANDA` fallback honesto; código
  muerto eliminado (`montecarlo()`, ramas `if False`).
- **D1**: `geoparquet.py` usa el DANE oficial del crosswalk (San Andrés 88001 / Providencia 88564).
- **Accesibilidad (A1–A10)**: `:focus-visible`, `role=radio`+`aria-checked` en vistas, `aria-live`,
  `role=heading`, skip-links, `inert` en gaveta plegada, contraste "Veredicto" (`--ink-dim`),
  `#ley-toggle` no enfocable en desktop, gauge `aria-hidden`, touch target del checkbox.
- **AR1/U10**: `try/catch` + estado de error "Reintentar"; `/historia` degrada sin romper.
- **Móvil V1/V2/V3**: selector sobre el veredicto, z-index leyenda, `aria-expanded`.
- **Color C1/C2/C3**: luminancia B1 en clusters/R1, gauge 48/52, copy "beige".
- **UX U2/U3/U6/U7**: atribución del veredicto (+`v-pcep`), dots navegables, CTA del paso 08.
- **Deploy R1/S2**: `vercel.json` con cache `immutable` + `nosniff`/`Referrer-Policy`/`X-Frame-Options`.
- **AR5/AR9/AR7**: rama `USAR_PARQUET` documentada, constantes nombradas, motores documentados.

**⏳ Requiere acción tuya (humano / R2 / revisión):** ver `REGENERAR_Y_SUBIR_R2.md`.
- Subir `resumen.json` a R2 (Track A) para que el veredicto en vivo muestre [29–72].
- Regenerar+subir datos del mapa (D1/E4) con revisión visual (Track B).
- **T1** repo público · **S1** rasterizar `og.png` · test en móvil real (V*/TU7) · comprimir puestos (R2).

**✅ Resuelto después (2026-06-13, segunda ronda):**
- **E3/M1 reconciliación de motores** — el choropleth, el conteo y las bandas pasaron al motor
  **parsimonioso** (el del veredicto). `geoparquet.py` usa `pred_share_R` en vez de `pred_cluster`;
  los clusters quedan solo como capa descriptiva. Impacto medido: 5 municipios cambian de líder,
  conteo 728→723, nacional municipal 60%→52%. Ahora mapa = veredicto = README = banda. **0 hallazgos
  `mayor` abiertos.**
- **TU7** — bloom de puestos aligerado en móvil (sin clusterizar).

**🔭 Deferido (mejoras menores):**
- **C5** atenuar choropleth donde la banda cruza 50; **U1** popup sensible a vista; **U5** buscador
  sin tildes (necesita campo normalizado en el dato); **AR3/AR4/AR10** tipado SDK / `bootstrap.ts` / `vitest`;
  cerrar **ADR-001/002**, **M5** Anexo A + cita; gesto swipe-to-open de la gaveta; iOS input <16px.

---

## Hallazgos confirmados por dimensión

> Severidad mostrada = **ajustada por el verificador adversarial**. Cuando difiere de la
> propuesta inicial, se indica (p. ej. *mayor→menor*).

### 1 · Temática / narrativa / honestidad editorial

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| T1 | 🟠 mayor | `index.html:196`, `historia.html:207` | El enlace "Código abierto · repositorio" → `github.com/sforero77/PrediccionVuelta2Col` devuelve **404 anónimo** (triple-confirmado: WebFetch, curl, API). No es typo: es el remoto real, el repo no es público. Un claim de "código abierto" con enlace muerto daña la credibilidad. | Hacer público el repo, o quitar "repositorio/código abierto/reproducible" hasta que sea accesible. |
| T2 | 🟡 menor *(mayor→menor)* | `historia.html:14` | `og:description` titula el método como "inferencia ecológica", justo la confusión que el proyecto corrige (el 2026 es matriz histórica × R1, **no** EI). Al compartir, el preview presenta la EI como el método titular. (La cita a `:21`/twitter era falsa; vive solo en og.) | Reformular og:description: "matriz de transferencia histórica aplicada a la 1ª vuelta de 2026, con backtest e incertidumbre a la vista". |
| T3 | 🟡 menor | `index.html:157` | El panel del index ya no describe el método 2026 (subtítulo = solo "De la Espriella vs. Cepeda · 21 jun"). El mecanismo solo vive en `historia.html`. El explorador no es autosuficiente. | Añadir una línea ("matriz de transferencia histórica aplicada a la 1ª vuelta") en el subtítulo o en el `details` "Límites y método". |
| T4 | 🟡 menor | `historia.html:104,146-147` | Cifras sin fuente: la 1ª vuelta (43.7/40.9/6.9/4.3) **desfasa ~0.8pp** del oficial reconciliado del propio repo (44.5/41.6, probablemente % sobre total vs sobre candidatos) sin declararlo; "Vargas Lleras→Santos 69%" no está anclado en ningún `.md` (el "Fico→90%" **sí** está en `fase4.md:34`). Contradice el tono "nada asumido, todo trazable". | Citar Registraduría para la 1ª vuelta y anclar/declarar el 69%; resolver el desfase de 0.8pp. |
| T5 | 🔵 mejora | `historia.html:133-134` | "10/10 reconciliadas" vs "seis elecciones" no se explica: 10 = rondas (R1+R2) de las 6 elecciones. | Aclarar "las 10 rondas de las 6 elecciones" en una frase. |

### 2 · Metodológica / reproducibilidad

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| M1 | 🟠 mayor | `src/despliegue/geoparquet.py:50-55` | **Mezcla de motores no declarada.** El punto por municipio desplegado (`pred_esp_r2`) lo produce el **motor de clusters** (data-driven, ~60% nacional), no el del veredicto (transporte/parsimonioso, 50.2%/P51). El conteo "lidera en N municipios" se calcula sobre el dato cluster. **Agravante:** `web/README.md:89-91` afirma falsamente que `pred_esp_r2` es la salida del motor parsimonioso — el doc contradice el código. | Declarar que el choropleth usa el motor de clusters (README, columna "motor" en el parquet, leyenda/popup), o regenerar `pred_esp_r2` con el motor del veredicto. |
| M2 | 🟠 mayor | `src/transporte/transporte_relativo.py:167` | La banda pública `[37,63]`/P51 sale de muestreo **Normal** con `s_oos` sobre n=4. La auditoría interna (`auditoria_metodologica.md:98`) recomienda literalmente la **t-Student(3)** `[31,71]`/P≈57 como "lo honesto". El visor publica la Normal, más estrecha, sin ADR ni nota que registre la decisión. (Ambas dejan a De la Espriella >50%; cambia el ancho, no el favorito.) | Adoptar la t(3) y actualizar `resumen.json`/front, **o** registrar un ADR/nota que justifique mantener la Normal. |
| M3 | 🟡 menor | `src/despliegue/web_data.py:81-92` | La banda municipal (MC) usa **solo 2018+2022** (n=2, bloques absolutos, outsider ×1.8) pero cuelga de un punto generado por **otro motor** (clusters, n=4). Tres configuraciones distintas cuyo encaje no se documenta. El clip+anclaje evita incoherencias visibles. | Documentar las tres configuraciones en `web_data.py`/`fase7`; idealmente alinear el MC al mismo conjunto y modelo del punto. |
| M4 | 🟡 menor | `docs/decisiones/ADR-001-…:5` | ADR-001 (unidad = municipio), base de toda la cadena en producción, sigue en estado "🟡 PROPUESTA". ADR-002 es internamente contradictorio (cabecera 🟢 vs cuerpo "propuesta"). | Cerrar formalmente ADR-001 y ADR-002 (estado "Aceptada" + fecha) antes del 21-jun. |
| M5 | 🔵 mejora | `docs/anexo_A_…:84-85,100-102` | Anexo A deja "pendiente" la decisión del puente EI (rpy2 vs PyEI) que **ya se resolvió** en ADR-002 (nslphom en R vía Rscript) → inconsistencia documental. La referencia 10 (modelo parsimonioso) sigue sin autores/año/venue. `requirements.txt`/`environment.yml` tampoco reflejan la decisión. | Cerrar la cita 10; actualizar Anexo A §7 + `requirements`/`environment` para reflejar nslphom/Rscript. |

### 3 · Rendimiento

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| R1 | 🟡 menor *(mayor→menor)* | `web/vercel.json` | Los chunks de Vite con hash de contenido (inmutables) se sirven con `Cache-Control: max-age=0, must-revalidate` → ~35 revalidaciones 304 por visita repetida (verificado: `Age=22886s`, aun así `max-age=0`). Devuelve 304, no re-descarga, por eso menor. | Añadir bloque `headers` en `vercel.json` para `/assets/(.*)` → `Cache-Control: public, max-age=31536000, immutable`. |
| R2 | 🟠 mayor | `config.ts:16` + R2 | `puestos_2026.geojson` (2.29 MB, 13 485 puntos) se sirve como `octet-stream` **sin compresión** (medido: gzip −87.7% → 283 KB, brotli −90.8% → 211 KB) y **sin `Cache-Control`**. El parquet (762 KB) y deptos (380 KB) tampoco se comprimen. | Subir `.geojson.gz` con `Content-Encoding: gzip` (o servir tras Worker/dominio con compresión); convertir puestos a parquet; añadir `Cache-Control` a los objetos R2. |
| R3 | 🟡 menor *(mayor→menor)* | `capa.ts:117-138` | La capa de 13 485 puntos usa `bloom` a nivel de capa sin `featureReduction`/`minScale`/clustering → caso propenso a jank en GPU móvil. **Item conocido y aceptado (TU7):** desktop carga en ~3s; falta medir FPS en móvil real. | En `esMovil()` reducir/desactivar el bloom y/o `FeatureReductionCluster`/filtro por zoom solo en esa capa. (Cierra TU7.) |
| R4 | 🔵 mejora *(menor→mejora)* | `main.ts:185-191` | Arranque **serial**: `await crearCapaMunicipios()` (WASM + fetch parquet + query + tessellate) bloquea antes de añadir deptos/puestos. El overlay lo enmascara bien. | Cargar deptos (380 KB) en paralelo; opcional `rel=preload` del WASM same-origin. |
| R5 | 🔵 mejora | `main.ts:28-30,166` | La capa puestos (2.29 MB) se fetchea **eager** (`whenLayerView` fuerza el LayerView) aunque arranca `visible=false` y la mayoría nunca abre esa vista. | Crear/añadir la capa de forma perezosa al seleccionar la vista "Puestos". |

### 4 · Datos / integridad en R2

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| D1 | 🟡 menor | `pronostico_web.parquet` · `geoparquet.py:35` | 2 de 1121 municipios tienen `dane` NaN: **San Andrés (88001)** y **Providencia (88564)**. Causa: `geoparquet.py:39-40` lee del crosswalk solo `[cod_mpio, dep, mun]`, **ignorando** la columna `dane` ya corregida (`OVERRIDE_DANE`). El render usa `cod_mpio`, así que no se rompe nada visible. | Que `geoparquet.py` lea la columna `dane` ya corregida del crosswalk que ya carga (backfill 88001/88564). |
| D2 | 🔵 mejora | `web/public/data/` → `dist/data/` | El build publica ~5.2 MB de GeoJSON/Parquet en Vercel (incl. `pronostico_2026.geojson`, que ni está en R2) como **peso muerto**: el runtime lee todo desde R2. Leve contradicción con "nada de datos en Vercel". (Ver también S3.) | Excluir `public/data/` del output, o limpiar en `prebuild`. |

### 5 · Seguridad / Deploy

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| S1 | 🟡 menor *(mayor→menor)* | `index.html:16`, `historia.html:16` | `og:image`/`twitter:image` → `…/og.png`, que **no existe (404)**; en repo solo está `og.svg` (las redes no renderizan SVG como OG). El preview al compartir sale sin imagen. TODO pendiente. | Rasterizar `og.svg` → `og.png` (1200×630) y commitear, o apuntar `og:image` a un PNG en R2. Verificar `curl -I` → 200 `image/png`. |
| S2 | 🟡 menor | `web/vercel.json` | Solo `Strict-Transport-Security` (default Vercel). Sin CSP, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `X-Frame-Options`, `Permissions-Policy`. Riesgo bajo (visor estático sin auth) pero las 3 primeras son triviales. | Añadir bloque `headers`: `nosniff` + `Referrer-Policy: strict-origin-when-cross-origin` + `X-Frame-Options: SAMEORIGIN`. CSP completa requiere más trabajo (workers WASM + R2 + fonts + Esri). |
| S3 | 🟡 menor | `public/data/` → `dist/data/` (~5.4 MB) | Misma raíz que D2, lente deploy: `*.geojson/*.parquet` están gitignored, pero entran al deploy **desde disco local** (Vite copia `public/`). Contradice `config.ts:10` ("solo HTML/JS/CSS"). | Sacar insumos de `public/`, vaciar `public/data` en `prebuild`, o paso de limpieza. |
| S4 | 🔵 mejora | `config.ts:11` | Producción depende de `pub-….r2.dev` — dominio **de desarrollo** de Cloudflare, *rate-limited*, sin SLA ni caché de borde. En un pico (día de elección) podría degradar la carga. CORS y range requests sí funcionan (206, ACAO:*). | Servir R2 tras un **dominio personalizado** con CDN de Cloudflare (mismo CORS). Cambio aislado en `config.ts:11`. |
| S5 | 🔵 mejora | `index.html:9`, `historia.html:9` | Comentarios `TODO: rasterizar og.svg → og.png` visibles en view-source en vivo. Deuda visible. | Eliminar los TODO al generar el `og.png` (subordinado a S1). |

### 6 · Responsive / Móvil

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| V1 | 🟡 menor *(mayor→menor)* | `index.html:159-177` | En la gaveta, el **selector de mapas** (`#views`) aparece **después** del `.verdict` (alto en móvil) → hay que scrollear para llegar a los botones. El intento previo con `order` se revirtió porque convertir `#panel` en flex reordenaba el `#sheet-handle` y rompía el peek. | Solo-móvil: `#panel{display:flex;flex-direction:column}` + `#sheet-handle{order:-1}` + subir `.seclabel,#views{order:0}` y empujar `.verdict` y resto con `order:1/2`. Verificar que el peek sigue mostrando solo el handle. |
| V2 | 🟡 menor *(mayor→menor)* | `index.html:90,124-125` | El chip de leyenda (`z-index:11`) flota **sobre** la gaveta abierta (`z-index:10`), solapando los controles inferiores. Por defecto arranca colapsado (chip pequeño), pero al expandir crece a 62vw×42vh. | Bajar `#leyenda` a `z-index:9` en `@media(max-width:640px)`, **o** ocultar la leyenda por JS al abrir la gaveta. |
| V3 | 🟡 menor | `index.html:150` + `main.ts:175` | El `#sheet-handle` controla la gaveta pero nunca actualiza `aria-expanded` (WCAG 4.1.2). El lector de pantalla no sabe si está abierta. | Tras el toggle: `handle.setAttribute('aria-expanded', String(abierto))` + `aria-controls="panel"`; inicializar `aria-expanded="false"` en el HTML. |

---

## Dimensiones 8–12 (corrida 2 · 45 confirmados)

### 8 · Estadística / correctitud inferencial

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| E1 | 🟠 mayor | `fase5_6_pronostico.md:27` vs `auditoria_metodologica.md:29` vs `transporte_relativo.py:153,167` | **Tres juegos de cifras OOS irreconciliables** para el mismo CV n=4: errores → sesgo +0.8/std 6.3; el reporte dice sesgo −1.8/std 6.7; el despliegue solo es reproducible con **+1.8 pp restado** y s_oos 6.7. El reporte imprime "−1.8 pp" pero el código hace `(punto − sesgo)` con sesgo **positivo**. El 50.2% no es trazable a un único vector de errores. | Congelar UN vector de errores OOS versionado; derivar sesgo/s_oos con `ddof=1`; que los 3 artefactos lo citen; imprimir el signo realmente aplicado; test que verifique punto/IC/P. |
| E2 | 🟡 menor *(mayor→menor)* | `transporte_relativo.py:168,170` | **P=51% es ruido, no señal.** z=(50.2−50)/6.7=0.03; el dígito de unidades de P queda bajo el piso de ruido (redondeo + dispersión entre semillas + incertidumbre de la propia σ: IC del σ con df=3 es [3.8, 25] pp). Coincide con `auditoria_metodologica.md:102` ("tratar como ≈ volado"). Se publica "51%" en index/historia/og/README. | No publicar P con resolución de 1 pp: "≈50% (indistinguible de un volado, n=4)" o rango P∈[0.45,0.55]. |
| E3 | 🟠 mayor | `web_data.py:84-91` + `montecarlo.py:90,98-101` | **La banda municipal no es un cuantil válido.** `banda_municipal()` descarta `mc_med` y trasplanta los semi-anchos del MC (n=2, motor analogía) sobre `pred_esp_r2` (motor clusters, n=4). El intervalo `[pred − lo_w, pred + hi_w]` no está centrado donde el MC dijo. El desplazamiento es sistemático (+2.66 pp medio, máx +12.7); **en 36+ municipios voltea la etiqueta** banda-cruza-50 (ej. 09082: MC mediana 48.7% [42,54], popup 61.4% [55,67]). | Re-correr el MC con el mismo motor del punto y usar `mc_lo/mc_hi`, **o** aplicar el desplazamiento `(pred − mc_med)` a toda la distribución y recomputar cuantiles. |
| E4 | 🟡 menor | `montecarlo.py:65-66,75` | **Ruido per-celda inventado:** `sd_base=0.04` plano + `×1.8` en filas outsider son juicios editoriales como varianza, contra el principio "puro estadístico" del módulo hermano. Además `spread` se cuenta dos veces (mezcla convexa + ruido aditivo `0.6·spread`). Se rotula al público como "Monte Carlo 95%". | Derivar la sd per-celda del bootstrap (como `transporte_relativo.py:134`); quitar el ×1.8 del núcleo; elegir UNA representación de la dispersión de analogía. |
| E5 | 🔵 mejora *(menor→mejora)* | `web_data.py:26,87` | `BANDA=15.0` ("semi-ancho ~95% nacional") es incorrecto (real ~13) y como fallback municipal sería **más ancho que la banda nacional** — pero el fallback **nunca se dispara** hoy (0 municipios sin MC), así que es código muerto + comentario inexacto. | Ligar el fallback a la mediana de semi-ancho MC (~6-8 pp); corregir el comentario. |
| E6 | 🔵 mejora *(menor→mejora)* | `web_data.py:99-100` | El "punto" publicado es la **mediana empírica MC**, no el estimador determinístico de `fase5_6`. Coinciden a 0.1 pp por la semilla fija (50.18→50.2), así que no hay efecto observable; la "asimetría" alegada es artefacto de redondeo. | Publicar el determinístico, o documentar que "punto" = mediana empírica con semilla/n fijos. |
| E7 | 🟡 menor *(mejora→menor)* | `transporte_relativo.py:153,157-161` | **Desajuste in-sample vs OOS:** el punto usa media de los 4 balotajes, pero el sesgo se estima leave-one-out (media de 3) y con peso distinto. Además los folds no son independientes (Petro 2018+2022; Santos 2010+2014) → n efectivo <4, banda aún más ancha que [37,63]. No se declara en el front. | Alinear el protocolo (LOO con mismos pesos, o reportar el punto como promedio LOO); degradar n efectivo (t con gl<3); declararlo en el front. |

### 9 · UX / experiencia de uso

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| U1 | 🟡 menor *(mayor→menor)* | `main.ts:42-46` + `popup.ts:86-112` | El popup de **pronóstico es el mismo en las 3 vistas**: en "Abstención" o "Geografía política" el clic encabeza con "X lidera aquí… cruza 50%" en vez del dato de la vista. Abstención y cluster sí están, pero como última línea. | Hacer el contenido sensible a `vistaActiva`: encabezar con abstención/cluster y plegar el pronóstico. |
| U2 | 🟡 menor *(mayor→menor)* | `index.html:172-173,164-171` | **"P(victoria) 51%" y "Banda 95% [37–63]" no dicen de quién** son. En un empate, 51/49 es justo lo que importa. El gauge no tiene `aria-label`. | "P(victoria) De la Espriella 51% · Cepeda 49%" y "Banda 95% de la cuota de De la Espriella"; `aria-label` en el gauge. |
| U3 | 🟡 menor | `main.ts:69` | `set("v-punto")` y `set("v-pcep")` escriben a ids **inexistentes** (no-op). El 49% de Cepeda se calcula y se descarta. | Añadir `<span id="v-pcep">` (cierra U2) o borrar las líneas; que `set` avise en dev si falta el id. |
| U4 | 🔵 mejora *(menor→mejora)* | `index.html:176-184` | El checkbox de empates queda al fondo del panel (descubribilidad baja en viewports cortos). *(La premisa de que "Cómo se lee" está mal ubicado es falsa: ya está bajo el selector.)* | `scrollIntoView`/pulso al cambiar de vista; subir el checkbox junto al selector. |
| U5 | 🟡 menor | `main.ts:122-135` | El buscador es **diacrítico-sensible**: el usuario teclea "Medellín" y el dato es "MEDELLIN" → 0 resultados con la grafía natural, sin estado vacío guiado. | Normalizar el término quitando tildes (o campo `mun_nombre_norm`); microcopy de "sin resultados". |
| U6 | 🔵 mejora *(menor→mejora)* | `historia.html:204-208`, `historia.ts:61-89` | El scrolly de 8 pasos no tiene "volver arriba" ni los dots son clicables/enfocables (son `<span>` pasivos). | Dots como `role=button`+`tabindex`+`scrollIntoView`+`aria-label`; enlace "volver arriba". |
| U7 | 🟡 menor | `historia.html:198`, `historia.ts:16` | El mapa de historia tiene `pointer-events:none`, pero el paso 08 dice **"Haz clic en cualquier municipio"** → cero respuesta. Promesa local incumplida. | Cambiar a CTA al mapa interactivo: "En el mapa interactivo, haz clic…". |
| U8 | 🔵 mejora | `index.html:182-184` + `main.ts:47` | El checkbox de empates **aparece/desaparece** (`display:none`) al cambiar de vista sin señal de que es contextual → se lee como glitch. | `disabled`+opacidad+texto "disponible en ¿Quién gana?", o agruparlo bajo la vista 0. |
| U9 | 🔵 mejora | `index.html:146` + `main.ts:113-114,178` | En móvil la leyenda arranca colapsada; al entrar a "Puestos" (la vista que **más depende de la leyenda**) el usuario no ve "tamaño = censo" por defecto, y la gaveta se cierra ocultando el "Cómo se lee". | Auto-expandir la leyenda al entrar a "Puestos", o mini-rótulo persistente "tamaño = censo". |
| U10 | 🟡 menor *(mejora→menor)* | `main.ts:182-195` | **Sin estado de error visible:** si R2/parquet falla, el `catch` solo hace `console.error` + oculta el overlay → "mapa en blanco misterioso" sin explicación, a 8 días de la elección. | En el `catch`, transformar el overlay en "No pudimos cargar el mapa · Reintentar". |

### 10 · Cartografía / color

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| C1 | 🟡 menor *(mayor→menor)* | `capa.ts:43,55-56` | El fix de luminancia B1 (azul oscurecido para igualar el rojo) **solo se aplica en `rPronostico`**; `rClusters` y `rR1` usan el azul claro `[33,102,172]` (~17 de gris más claro que el rojo) → reintroduce "el mapa se ve más rojo que el dato" en Geografía política y en el 1er mapa del scrolly. | Importar `DIVERG` y usar `izqFuerte/izqMedio/derFuerte/derMedio` en clusters y R1 (fuente única). |
| C2 | 🟡 menor *(mayor→menor)* | `index.html:59` vs `capa.ts:29`, `main.ts:106` | La zona neutral del gauge es **47/53**, pero el corte "empate" del mapa y el toggle son **48/52** (la tarea TV4 quedó a medias, marcada completa). Debilita la coherencia del "empate técnico". | Cambiar los stops a `48%/52%`; reabrir/cerrar TV4. |
| C3 | 🟡 menor | `main.ts:23` vs `capa.ts:29` | El copy "Cómo se lee" dice **"El gris central es zona de empate"**, pero el mapa pinta el empate en **beige** `#f0e2aa` (elegido a propósito para no leerse como "sin datos"); el gauge sí usa gris. Texto y render se contradicen. | Cambiar el copy a "beige", y/o teñir el tramo neutral del gauge con el beige. |
| C4 | 🟡 menor | `capa.ts:63-76` vs `:30,72` | La rampa de abstención (amarillo→rojo→púrpura) **reutiliza los cálidos del eje De la Espriella** (Δ RGB ~45-47). Con la misma leyenda en pantalla, naranja-rojo carga dos significados opuestos al alternar vistas. | Rampa secuencial de matiz único no-rojo/azul (viridis o cian→morado). |
| C5 | 🟡 menor *(al límite con mayor)* | `capa.ts:26-32` | El choropleth pinta **colores sólidos de certeza** ignorando el ancho de banda: **103 de 105** municipios de la clase sólida "De la Espriella 52-58%" tienen banda MC que cruza 50%. El mapa "se ve decidido" donde el veredicto es "empate técnico". | Modular opacidad/textura donde la banda cruza 50 (apunta a las clases **medias**, no a los extremos, que sí están justificados). |
| C6 | 🔵 mejora | `capa.ts:27-31` | Los cortes externos **42/58** son redondos sin derivación documentada (el proyecto ya calcula anchos de banda que podrían anclarlos). *(La parte "centrar el empate en 50.2" es un falso positivo: 50.0 es el pivote correcto para un mapa por municipio.)* | Comentar 42/58 como cortes editoriales, o derivarlos del ancho de banda municipal. |
| C7 | 🔵 mejora *(baja confianza)* | `capa.ts:47,128-130` | El oliva "Derecha eliminada" *(proximidad al beige refutada; es decisión documentada)*; los puestos chicos (1.4 px) casi desaparecen bajo el bloom *(solapa con TU7)*. Cita de línea errónea en el hallazgo. | Subir el tamaño mínimo de puestos a ~2.2 px o escalar por raíz del censo. |

### 11 · Accesibilidad (WCAG 2.1 AA)

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| A1 | 🟡 menor *(mayor→menor)* | `index.html` (sin reglas `:focus`) | **Cero estilos `:focus`/`:focus-visible`** en todo el sitio. Los controles dependen del anillo por defecto del navegador (débil sobre fondos oscuros translúcidos). Degrada, no elimina (nunca hay `outline:none`). WCAG 2.4.7. | `:focus-visible{outline:2px solid var(--ink);outline-offset:2px}` global + variante para `.vbtn.on`. |
| A2 | 🟡 menor *(mayor→menor)* | `main.ts:51,91-95,114` | Al cambiar de vista se reescriben "Cómo se lee", resumen y leyenda **sin live region** (ningún `aria-live`/`role=status`): el cambio es silencioso para lectores de pantalla. WCAG 4.1.3. | `aria-live="polite"` en `#resumen` y `#comoselee`; `aria-pressed` en los `.vbtn`. |
| A3 | 🟡 menor *(mayor→menor)* | `index.html:164-171` | El **gauge del veredicto** está hecho 100% de spans sin `role`/`aria-label` (el popup sí tiene `role=img`, asimetría). WCAG 1.1.1. *(Atenuado: los números ya están en texto en `.vfacts`/`.takeaway`.)* | `aria-hidden="true"` al gauge (la info ya está en texto), o `role=img`+`aria-label` dinámico para paridad con el popup. |
| A4 | 🟡 menor | `index.html:80-84` + `main.ts:39-54` | Los 4 botones de vista son un **grupo radio-like sin semántica** (`.on` es el único estado): el lector anuncia "botón" ×4 sin decir cuál está activo. WCAG 4.1.2 (nivel A). | `role=radiogroup`+`aria-label` en `#views`; `role=radio`+`aria-checked` (o `aria-pressed`) en cada `.vbtn`. |
| A5 | 🟡 menor | `index.html:52` | `--ink-faint` (#847e71) da **4.31:1 sobre `--panel-2`** (<4.5 para el rótulo "Veredicto" de 9.5 px). WCAG 1.4.3. *(TV1 solo lo arregló contra `--bg`.)* | Usar `--ink-dim` (6.77:1) para texto pequeño sobre `--panel-2`, o aclarar `--ink-faint` a ~#8d8779. |
| A6 | 🟡 menor | `index.html:146,95` + `main.ts:177` | En desktop `#ley-toggle` es un `<button>` real **que no hace nada** (el handler solo actúa si `esMovil()`): tab-stop interactivo muerto. | En desktop renderizar "Leyenda" como `<span>`/`<h2>` no enfocable; reservar el `<button>` para móvil. |
| A7 | 🟡 menor | `index.html:160,176` | **Sin jerarquía de headings** en index: el único es `<h1>`; "Veredicto" y "Mapas" son `<div>` → no se puede navegar por encabezados. WCAG 1.3.1. *(historia.html sí tiene `<h2>` por paso.)* | Convertir "Veredicto"/"Mapas" en `<h2>` (idénticos vía clase). |
| A8 | 🟡 menor | `index.html:150-153,116` + `main.ts:175` | La gaveta plegada usa solo `translateY` (no `inert`/`display:none`): los controles internos quedan **tabulables fuera de pantalla** detrás del mapa. WCAG 2.4.3. | `inert` (o `aria-hidden`+manejo de `tabindex`) al contenido cuando la gaveta no está `.abierto`. |
| A9 | 🔵 mejora | `index.html:183` | **Touch targets sub-mínimos:** el checkbox de empates (~17 px) es el caso sólido (<24 px de WCAG 2.2 AA). *(El `.vbtn` cumple ~50 px — falso positivo; `#ley-toggle` ~24 px borderline.)* | Padding al `<label>` de empates para área táctil ≥44 px. |
| A10 | 🟡 menor *(mayor→menor)* | `index.html`, `historia.html` | **Sin skip-link:** el usuario de teclado tabula por el mapa + sus ~5-6 controles antes de llegar al veredicto. WCAG 2.4.1 (nivel A). | `<a class="skip" href="#panel">` (index) / `#story` (historia) como primer elemento del `<body>`, visible al `:focus`. |

### 12 · Arquitectura / calidad de código

| # | Sev. | Ubicación | Hallazgo | Recomendación |
|---|---|---|---|---|
| AR1 | 🟠 mayor | `historia.ts:18-29` | **`start()` sin `try/catch`** (a diferencia de `main.ts`) ni overlay ni timeout: si `crearCapaMunicipios()` rechaza (R2/WASM/CORS), es una promesa no capturada → `observar()` nunca corre, el mapa queda en blanco, sin scrolly y **sin error**. | `try/catch` como `main.ts` + estado de fallo visible; extraer un helper de bootstrap compartido (ver AR4). |
| AR2 | 🟡 menor *(mayor→menor)* | `main.ts:69` | (= U3 desde la lente de código) `set("v-pcep")` a id inexistente; el patrón `set` traga el error y oculta la desincronización HTML/TS (`historia.ts:55` sí tiene su par `h-pcep`). | Añadir el span o borrar la línea; `set` con `console.warn` en dev. |
| AR3 | 🟡 menor *(mayor→menor)* | `capa.ts` + `main.ts` + `historia.ts` (varios `as any`) | El SDK se maneja casi todo con **`as any`**, anulando `strict:true` justo en la frontera de más riesgo (ParquetLayer beta). El SDK **sí** trae typings completos. Solo deuda (sin efecto runtime). | Tipar fronteras (`FeatureLayer`, `MapView`, `__esri.HitTestResult`, `HTMLArcgisMapElement`); reservar `as any` solo para props beta, comentado. |
| AR4 | 🟡 menor *(mayor→menor)* | `main.ts:185-203` vs `historia.ts` | **Duplicación** literal: bootstrap ready/listener, `m.add` de capas, helper `set` (idéntico ×2) y fetch de resumen. La divergencia de manejo de errores (AR1) ya es consecuencia. | Extraer `bootstrap.ts` con `montarMapa()`, `setText()`, `cargarResumen()`. |
| AR5 | 🟡 menor | `config.ts:21-23` + `capa.ts:82-88` | El "plan B" `USAR_PARQUET=false` es **ilusorio**: la rama lee `pronostico_2026.geojson` de R2, que da **404** (verificado). Si el WASM beta fallara, poner `false` no rescataría el sitio. | Subir el geojson a R2 (plan B real), eliminar la rama, o documentar que es teórica. |
| AR6 | 🟡 menor | `transporte_relativo.py:127-145,158,132` | **Código muerto** en el pipeline: `montecarlo()` definida pero nunca llamada (¡y encarna OTRA metodología!); ramas `if False` (línea 132, 158 `sh_pt=…None`). Riesgo de editar la rama equivocada al recalibrar. | Borrar `montecarlo()` huérfana y las ramas `if False`. |
| AR7 | 🟡 menor | `montecarlo.py` vs `transporte_relativo.py` | **Dos motores MC contradictorios** alimentan la web: el heurístico (endoso Paloma 0.85, ×1.8 outsider, turnout ±15%) hace las bandas **municipales**; el puro hace el veredicto **nacional**. El público no sabe que la banda del popup viene de un motor que el del veredicto rechaza. | Un solo motor de incertidumbre, o declarar explícitamente la diferencia en popup/historia. |
| AR8 | 🟡 menor | `web_data.py:59-69` | `fuente()` **re-descarga todos los parquet** cada corrida (sin ETag, `r.read()` completo en RAM) y no hay transaccionalidad entre los 6 outputs (solo 2 usan `tmp+os.replace`): un fallo de R2 a media corrida deja artefactos mezclados fresco/viejo. | `If-None-Match`/`--refresh`; `shutil.copyfileobj`; staging dir + promote, o `tmp+os.replace` en los 4 outputs no atómicos. |
| AR9 | 🔵 mejora | `main.ts:183,147` + `capa.ts:123,130` | **Números mágicos:** `15000` (timeout), `120` (throttle hover), params de `bloom`, stops de tamaño — literales sin constante. *(Los hiperparámetros del MC en Python sí están comentados.)* | Constantes nombradas (`TIMEOUT_LOADING_MS`, `HOVER_THROTTLE_MS`, etc.). |
| AR10 | 🔵 mejora | `web/` (sin tests) | **Cero tests de front:** `titleCase()`, `tituloPopup()`, redondeo `espR/cepR`, inversión del gauge — funciones puras de alto riesgo de regresión, justo las que ya fallaron (v-pcep). | Añadir `vitest`; exportar y cubrir las funciones puras. |
| AR11 | 🔵 mejora | `main.ts:61` + index/historia HTML | El 50.2/37/63/51 vive **horneado en ≥3 sitios** (`RESUMEN_FALLBACK` + posiciones inline del gauge en 2 HTML). Hoy coinciden con `resumen.json`, pero una recalibración obliga a editar a mano 4 lugares. | HTML como placeholders neutros que `cargarResumen()` rellena siempre; derivar las posiciones del gauge del dato. |

---

## Plan de acción priorizado

### Antes del 21-jun · honestidad de la cifra (alto valor)

1. **[E1] Reproducibilidad del 50.2%:** congelar un único vector de errores OOS, reconciliar las
   3 cifras de sesgo/std, e imprimir el signo realmente aplicado (`+1.8 pp restado`).
2. **[E3] Validez de las bandas municipales:** dejar de trasplantar semi-anchos sobre un punto de
   otro motor — re-centrar la distribución o re-correr el MC con el motor del punto. Voltea la
   etiqueta de competitividad en 36+ municipios.
3. **[M2] Banda t(3) vs Normal:** adoptar la t(3) `[31,71]` o registrar un ADR que justifique la
   Normal. **Decisión metodológica que afecta el número público — requiere tu criterio.**
4. **[E2/C5] Bajar el tono de certeza:** P como "≈50% (volado, n=4)"; atenuar opacidad/textura en
   las clases medias del choropleth donde la banda cruza 50.
5. **[M1] Reconciliar mapa y veredicto:** corregir `README:89-91` y declarar que el choropleth
   usa el motor de clusters.

### Antes del 21-jun · robustez y deploy (bajo costo)

6. **[AR1/U10] Manejo de error:** `try/catch` + estado de fallo visible en `historia.ts` y en el
   `catch` de `main.ts` ("No pudimos cargar el mapa · Reintentar").
7. **[R2] Comprimir `puestos_2026.geojson`** en R2 (gzip) + `Cache-Control`.
8. **[R1/S2] `vercel.json` headers:** cache `immutable` de `/assets/*` + `nosniff`/`Referrer-Policy`/`X-Frame-Options`.
9. **[S1] Rasterizar `og.png`** (1200×630) y commitear.
10. **[T1] Hacer público el repo** — o quitar "código abierto". *(Solo el dueño.)*

### Pulido rápido (mayormente mecánico, 1-2 commits)

11. **[Accesibilidad A1-A8,A10]** `:focus-visible` global, `role=radio`+`aria-checked` en vistas,
    `aria-live` en resumen/cómo-se-lee, `<h2>` para Veredicto/Mapas, `inert` en gaveta plegada,
    skip-link, contraste de "Veredicto" (`--ink-dim`), `#ley-toggle` no enfocable en desktop.
12. **[V1/V2/V3]** Móvil: subir el selector de mapas, bajar z-index de la leyenda, `aria-expanded`.
13. **[U2/U3] Atribución del veredicto:** "P De la Espriella 51% · Cepeda 49%" (añade el span
    `v-pcep` que ya se calcula); etiquetar a quién pertenece la banda.
14. **[C1/C2/C3] Color:** propagar la luminancia B1 a clusters/R1; gauge a 48/52; copy "beige".
15. **[U5/U7] Copy/UX:** normalizar tildes en el buscador; CTA del paso 08 de historia.
16. **[D1]** Backfill `dane` de San Andrés/Providencia en `geoparquet.py`.
17. **[T2/T3/T4/T5]** Microcopy: og:description fiel, método en el index, fuentes de cifras, "10/10".

### Deuda / mejora (post-publicación)

18. **[E4/E5/E6/E7/AR7] Limpieza estadística:** sd per-celda derivada de datos, quitar ×1.8 del
    núcleo, alinear protocolo LOO, un solo motor de incertidumbre (o declararlo).
19. **[AR3/AR4/AR6/AR10/AR11] Código:** tipar fronteras del SDK, extraer `bootstrap.ts`, borrar
    código muerto (`montecarlo()`, `if False`, rama `USAR_PARQUET=false`), añadir `vitest`, DRY del 50.2.
20. **[M3/M4/M5]** Documentar las 3 configuraciones de motor; cerrar ADR-001/002; Anexo A + cita 10.
21. **[R3/C7] TU7:** FPS de puestos en móvil real + tamaño mínimo de marcador.
22. **[R4/R5/AR8]** Carga paralela/perezosa de capas; idempotencia de `web_data.py`.
23. **[S3/D2/S4]** Limpiar `public/data` del deploy; dominio personalizado para R2.

### Solo-humano / dispositivo

- Hacer público el repo (T1) · decisión de la banda (M2) · test en móvil real (R3/V\*) ·
  simulador de daltonismo · revisión editorial/legal final · fuente oficial de la 1ª vuelta (T4).

---

## Hallazgos descartados por el verificador

7 hallazgos brutos no sobrevivieron la verificación adversarial. Notables:

- La cita de "inferencia ecológica" en `twitter:description:21` (T2) era **falsa** — vive solo en
  `og:description:14`.
- La afirmación de que la escala divergente **colapsa en luminancia para daltónicos** (A11) es un
  **falso positivo**: azul-naranja es el eje divergente CVD-safe canónico (ColorBrewer RdBu); la
  simulación de deuteranopia/protanopia da ΔE ≈ 34-40, muy por encima del umbral de distinción.
  El mecanismo alegado (colisión en daltonismo) es empíricamente falso.
