# 04 · Auditoría UX / UI

> **Objetivo:** verificar que la interfaz es **usable, clara, responsiva y accesible** en
> todos los flujos — explorador, popups, buscador y scrollytelling — para un lector general
> que no conoce el modelo.

**Superficie:** `web/index.html` (layout/panel), `web/historia.html` (scrolly),
`web/src/main.ts` (interacción/estado), `web/src/popup.ts` (popup).

> **Estado:** ✅ revisado **y verificado en navegador** (localhost:5174). **2 🟠 · 6 🟡 · 1 🔵.**
> Desktop sólido y bien jerarquizado; **el móvil no está resuelto** — confirmado en vivo: la hoja
> de estilos tiene **0 media queries**, a 360px el panel ocupa 94% y el buscador colapsa. Consola
> limpia (sin errores) y la capa de 13.485 puntos carga sin congelar en desktop.

---

## A. Layout y jerarquía (explorador `index.html`)

- [x] Jerarquía clara: kicker → título → veredicto → mapas → resumen → límites (`index.html:64-95`).
- [x] Panel 340px no tapa el grueso del mapa en pantallas comunes de escritorio.
- [x] Panel con scroll interno (`max-height:calc(100vh-32px); overflow-y:auto`, `:20-21`).
- [x] Controles (search/zoom/home top-right, leyenda bottom-right) no se solapan **en desktop**.
- [x] Leyenda 260px legible junto al mapa.
- [x] z-index ordenado: panel(10) < ctrls(11) = leyenda(11), sin enterrados.

## B. Navegación y estado

- [x] Las 4 vistas conmutan y solo una queda `.on` (`main.ts:33-35`).
- [x] La leyenda se actualiza con el renderer activo (capa.renderer cambia → arcgis-legend reacciona).
- [x] El texto "Cómo se lee" cambia por vista y la describe (`main.ts:36`).
- [x] "Puestos" oculta el coroplético y muestra puntos, y viceversa (`main.ts:32-33`).
- [~] El toggle de empates: al pasar a "Puestos" el `featureEffect` **queda en la capa oculta** (no se limpia); inocuo (capa invisible) y el checkbox conserva estado coherente, pero es un efecto colgado (ver H6).
- [x] Enlaces "← Ver la historia" / "Explorar el mapa →" navegan entre páginas (`index.html:65`, `historia.html:60`).
- [x] Estado inicial sano: vista 0 `.on`, leyenda y resumen cargados (`main.ts:40,84-85`).

## C. Buscador de municipios

- [x] Busca por `mun_nombre` y `dep_nombre` (`main.ts:75`).
- [x] `includeDefaultSources=false` — no busca direcciones globales (`main.ts:74`).
- [ ] **Homónimos indistinguibles:** `displayField:"mun_nombre"` solo → dos municipios con igual nombre en distinto departamento se ven idénticos en el dropdown (ver H4).
- [x] Placeholder claro ("Buscar municipio…", `main.ts:76`).
- [~] El resultado centra/zoom al municipio (comportamiento por defecto de arcgis-search), pero **no abre el popup** automáticamente — el usuario debe hacer clic después.
- [~] **Las 2 features fantasma** (nombre null / `LUXEMBURGO CONSULADOS`) están en la fuente del buscador y podrían aparecer como resultados vacíos/raros (ver eje 02-H1).

## D. Popup por municipio (`popup.ts`)

- [x] Abre al clic con municipio, departamento, lectura, competitividad, cluster, abstención (`popup.ts:64,77-79`).
- [x] Gráfica (barras + barra dividida + banda) con `min-width:260px` (`popup.ts:29`).
- [x] Nombres largos: `ellipsis` en el rótulo de candidato (`popup.ts:21`).
- [~] Banda y línea 50% visibles; **bandas degeneradas** (`lo=0`/`hi=100`) muestran "0"/"100" pegados a los bordes (ver eje 02-H4).
- [x] Acciones ArcGIS desactivadas (`overwriteActions:true, actions:[]`, `popup.ts:65-66`).
- [x] **Verificado en navegador:** el popup hereda `calcite-mode-dark` (fondo `#2b2b2b`); el texto claro es legible (cuerpo 11:1, lectura 7.7:1). No es el riesgo que se temía.
- [x] Cierra con la X estándar; no bloquea el mapa.

## E. Carga, rendimiento y estados límite

- [~] GeoJSON de 1.186 features (~2 MB) carga de una; sin indicador de progreso explícito (el resumen muestra "calculando…").
- [x] **13.485 puntos** en un solo `GeoJSONLayer` (~2.2 MB): **verificado en desktop** — el toggle a "Puestos" renderiza en ~3 s sin congelar; leyenda y "cómo se lee" se actualizan. Pendiente solo equipos modestos/móvil (ver H5).
- [x] El resumen muestra "calculando…" y luego valor o "—" (`index.html:86`, `main.ts:55`).
- [~] Si la query falla → `catch` → "—" (`main.ts:55`); **pero** el fallback `?? 52` puede mostrar 52.0 fabricado (eje 02-H5).
- [x] **Sin errores de consola** en el flujo normal (verificado: solo logs de Vite y "Using Calcite Components 5.1.0"; 0 errores/excepciones).
- [x] Fuentes con fallback (`Georgia`, `system-ui`, `monospace`, `:16`).

## F. Responsividad / móvil

- [ ] **Panel de ancho fijo 340px sin media queries:** en un teléfono de ~360–390px el panel ocupa casi toda la pantalla y deja el mapa inservible (ver H1).
- [ ] **`viewport-fit=cover` sin `safe-area-inset`:** no hay padding para el notch; controles/panel pueden recortarse en iPhone (ver H3).
- [ ] **Buscador `max-width:calc(100vw - 380px)`** (`index.html:47`): en pantallas < 380px da ancho **negativo → 0**; el buscador colapsa (ver H2).
- [x] El scrollytelling usa scroll nativo + IntersectionObserver → funciona en táctil (`historia.ts:42-64`).
- [~] Targets táctiles: botones de vista (~`padding:10px 12px`) y checkbox son operables, pero el checkbox nativo y los enlaces de 6–7px de padding quedan algo pequeños para el pulgar.
- [~] El popup en móvil hereda el posicionamiento ArcGIS; con panel fijo encima puede quedar apretado (revisar en vivo).

## G. Scrollytelling (`historia.html`)

- [x] El mapa de fondo cambia por paso (`data-view` → renderer, `historia.ts:51-59`).
- [x] Barra de progreso superior refleja el scroll (`historia.ts:69-72`).
- [x] Tarjetas inactivas (opacidad .22) vs activas (1) comunican foco (`historia.html:27-28`).
- [~] El scrim radial (`historia.html:16`) oscurece la zona izquierda; como la tarjeta va centrada y el mapa detrás es contexto, es aceptable, pero tapa parte del mapa donde el ojo cae.
- [x] Nav fija "Explorar el mapa →" siempre disponible (`historia.html:60`).
- [x] Sin scroll-jacking: usa scroll nativo (no hijack).

## H. Accesibilidad (a11y)

- [x] Botones de vista son `<button>` reales y operables por teclado (`main.ts:28`).
- [x] El checkbox de empates está dentro de un `<label>` → operable por teclado (`index.html:87-89`).
- [x] Foco visible: **no** hay `outline:none` sin reemplazo (se conserva el foco por defecto).
- [~] Orden de tabulación: el panel va primero en el DOM, luego ctrls; razonable, no verificado en vivo.
- [~] **La info del coroplético depende de leyenda textual** (sí existe), pero la barra del veredicto y el split del popup transmiten resultado **solo por color + número**, sin etiqueta de rol (ver eje 05).
- [ ] **Sin ARIA en las gráficas del popup** (barras DOM sin `role`/`aria-label`): un lector de pantalla no las interpreta (ver H7).
- [x] `lang="es"` en ambas páginas.
- [ ] **`prefers-reduced-motion` no respetado:** `rise`, `pulse` y las transiciones del scrolly se ejecutan siempre (ver H8 / eje 05-G).
- [~] Contraste: `--ink`/`--ink-dim` cumplen AA; `--ink-faint #6c675d` (~3.4:1) **no** para texto pequeño (ver eje 05-B).

## I. Microcopy e i18n

- [x] Copy de interacción en español, sin restos en inglés en el HTML/TS.
- [x] Mensajes de estado ("calculando…", "—") claros.
- [ ] **Tooltips de los controles ArcGIS (zoom/home/search) probablemente en inglés:** no se configura locale del SDK → "Zoom in", "Default extent", "Search" por defecto (ver H9).
- [~] Formato numérico: el popup de puestos muestra `censo {censo}` **sin separador de miles** ("12417" en vez de "12.417", `capa.ts:81`); las cuotas usan punto decimal (lector colombiano usa coma) (ver H9).

---

## Hallazgos

| # | Sev | Ubicación (archivo:línea) | Hallazgo | Recomendación |
|---|-----|---------------------------|----------|---------------|
| 1 | 🟠 | `index.html:20` (sin media queries) — **verificado en vivo** | Panel fijo de **340px** sin responsividad. Confirmado contra la hoja de estilos cargada: **0 media queries** (max/min-width). A 390px el panel ocupa **87%** del ancho (mapa visible ≈34px); a 360px ocupa **94%** (mapa ≈4px); a 320px **desborda** (106%). La app es de facto solo-desktop. | Añadir media query < 640px: panel a `position:fixed;bottom:0` como hoja deslizable o ancho 100% con altura reducida; mapa visible por defecto. |
| 2 | 🟠 | `index.html:47` — **verificado en vivo** | `arcgis-search{max-width:calc(100vw - 380px)}` → a 390px da **10px**, a 360px **−20px** y a 320px **−60px** → el buscador colapsa/desaparece en móvil. | Usar `min()`/`clamp()` o media query: `max-width:min(288px, calc(100vw - 32px))`. |
| 3 | 🟡 | `index.html:5,46,48` | `viewport-fit=cover` sin `env(safe-area-inset-*)`: el notch/barra puede recortar panel y controles en iPhone. | Añadir `padding` con `env(safe-area-inset-top/right)` a `#panel` y `#ctrls`. |
| 4 | 🟡 | `main.ts:75` | Buscador con `displayField:"mun_nombre"` no distingue homónimos (p. ej. varios "San Antonio"). | Usar un `displayField` compuesto o `suggestionTemplate` con `{mun_nombre}, {dep_nombre}`. |
| 5 | 🟡 | `capa.ts:70-83` / `main.ts:32` — **parcialmente verificado** | 13.485 puntos en un `GeoJSONLayer`: en **desktop** carga en ~3 s sin congelar (verificado). Riesgo de jank pendiente solo en equipos modestos/móvil. | Probar FPS en móvil; considerar `FeatureReductionCluster` o reducir puntos por zoom. |
| 6 | 🔵 | `main.ts:32,61-67` | `featureEffect` de empates queda colgado en la capa al cambiar a "Puestos" (inocuo, capa oculta). | Limpiar `capa.featureEffect=null` al entrar a "Puestos" para estado prolijo. |
| 7 | 🟡 | `popup.ts:28-60` | Las gráficas del popup son `<div>` sin `role`/`aria-label`; invisibles para lectores de pantalla. | Añadir `role="img"` + `aria-label` con el resumen textual (ya está en el bloque de texto del popup; reutilizarlo). |
| 8 | 🟡 | `index.html:23,_`, `historia.html:24,27` | `prefers-reduced-motion` ignorado (`rise`, `pulse`, transiciones del scrolly). | Envolver animaciones en `@media (prefers-reduced-motion: no-preference)`. |
| 9 | 🟡 | `main.ts` (sin locale) + `capa.ts:81` | Tooltips ArcGIS por defecto en inglés; censo de puestos sin separador de miles; decimales con punto (no coma colombiana). | Configurar locale `es` del SDK; formatear `censo` con `toLocaleString('es-CO')`. |

**Resumen del eje:** UX de escritorio clara, jerarquizada y bien rotulada; el **móvil no está resuelto** (H1, H2) y la **a11y tiene huecos** (ARIA en gráficas, reduced-motion, contraste de `--ink-faint`). Nada rompe el flujo desktop, pero H1/H2 deben atenderse si el visor se difunde por redes (tráfico mayoritariamente móvil).
