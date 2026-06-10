# 04 · Auditoría UX / UI · Ronda 2 (post-fix)

> **Objetivo:** verificar que la interfaz es **usable, clara, responsiva y accesible** en todos los
> flujos. Foco: confirmar el responsive móvil y la a11y añadidos, y cazar regresiones.

**Superficie:** `web/index.html`, `web/historia.html`, `web/src/main.ts`, `web/src/popup.ts`.

> **Estado R2:** ✅ revisado **y verificado en navegador** (localhost:5174). **0 🔴 · 0 🟠 · 2 🟡.**
> Los dos bloqueantes de móvil de R1 están corregidos (media query + buscador acotado, verificados
> en la hoja de estilos cargada). Solo queda pendiente la **prueba en un dispositivo móvil real**.

---

## A. Layout y jerarquía (explorador)

- [x] Jerarquía clara: kicker → título → veredicto → mapas → resumen → límites (verificado en vivo).
- [x] El panel no tapa el grueso del mapa en escritorio.
- [x] El panel hace scroll interno (`max-height` con safe-area, `index.html:21`).
- [x] Controles y leyenda no se solapan en escritorio.
- [x] z-index ordenado: panel(10) < ctrls(11) = leyenda(11).

## B. Navegación y estado

- [x] Las 4 vistas conmutan; solo una `.on` (verificado en vivo).
- [x] La leyenda se actualiza con el renderer activo (verificado al pasar a "Puestos").
- [x] El "Cómo se lee" cambia por vista.
- [x] Al pasar a "Puestos" se limpia el `featureEffect` (`main.ts:35`) — corregido (04-H6 de R1).
- [x] El toggle de empates se **re-aplica** vía `aplicarEmpates()` al volver a una vista de mapa (`main.ts:36,63`).
- [x] Enlaces historia ↔ explorador funcionan.
- [x] Estado inicial sano (vista 0 activa, resumen "728 de 1121" cargado).

## C. Buscador de municipios

- [x] Busca por `mun_nombre` y `dep_nombre` (`main.ts:83`).
- [x] `includeDefaultSources=false`.
- [x] **Homónimos distinguibles:** `suggestionTemplate:"{mun_nombre}, {dep_nombre}"` (`main.ts:84`) — corregido.
- [x] Sin features de exterior/fantasma en la fuente (GeoJSON ya filtrado a 1.121).
- [x] Placeholder claro; el resultado enfoca el municipio.

## D. Popup por municipio

- [x] Abre al clic; muestra municipio, depto, lectura, competitividad, cluster, abstención (verificado en BELLO).
- [x] La gráfica renderiza sin desbordes; ellipsis en nombres largos.
- [x] Banda y línea del 50% visibles; bandas degeneradas muestran su nota (`popup.ts:57-60`).
- [x] Acciones ArcGIS desactivadas (`overwriteActions`, `actions:[]`).
- [x] **Legible sobre fondo oscuro:** verificado en vivo, popup `#2b2b2b`, contrastes 4.7–11:1.
- [x] El censo de "Puestos" con separador de miles (`capa.ts:85`, `fieldInfos digitSeparator`).

## E. Carga, rendimiento y estados límite

- [x] El GeoJSON de 1.121 municipios carga y la capa queda `loaded` (verificado en vivo).
- [x] La capa de **13.485 puntos** no congela en escritorio (~3 s). Móvil real **diferido (TU7)** (ver H1).
- [x] El resumen muestra "calculando…" y luego el valor; nunca queda colgado.
- [x] Si la query falla → "—" (fallback `?? 52` eliminado).
- [x] **Sin errores de consola** en el flujo normal (verificado: solo Vite + Calcite).
- [x] Fuentes con fallback (`Georgia`, `system-ui`, `monospace`).

## F. Responsividad / móvil

- [x] A < 640px el **panel pasa a hoja inferior** (`@media max-width:640px`, `index.html:55-63`) — regla presente y parsea (verificado por `matchMedia`/CSSOM).
- [x] El buscador no colapsa: `max-width:min(288px, calc(100vw - 32px))` (`index.html:49`) — corregido.
- [x] `safe-area-inset` aplicado a panel y controles (`index.html:21,48,59`).
- [~] La leyenda se reposiciona a `bottom:calc(52vh + 8px)` en móvil (`index.html:61`); lógicamente no se solapa, **pendiente de confirmar en render real** (ver H1).
- [x] El scrollytelling usa scroll nativo + IntersectionObserver (táctil OK).
- [~] Targets táctiles: botones de vista y checkbox razonables; no medidos en dispositivo.
- [~] Popup en móvil: hereda posicionamiento ArcGIS; **pendiente de confirmar** en pantalla estrecha.

## G. Scrollytelling (`historia.html`)

- [x] El mapa de fondo cambia con el paso activo (`historia.ts`).
- [x] La barra de progreso refleja el scroll.
- [x] Tarjetas activas/inactivas comunican foco.
- [x] Nav fija "Explorar el mapa →" siempre disponible.
- [x] Sin scroll-jacking (scroll nativo).

## H. Accesibilidad (a11y)

- [x] Botones de vista operables por teclado; checkbox con `<label>`.
- [x] Foco visible (sin `outline:none` sin reemplazo).
- [~] Orden de tabulación: panel → controles; razonable, no auditado con lector real.
- [x] La info del coroplético no depende solo del color (leyenda textual + etiquetas).
- [x] **Gráficas del popup con `role="img"` + `aria-label`** (`popup.ts:62-66`) — añadido.
- [x] `lang="es"` en ambas páginas.
- [x] **`prefers-reduced-motion` respetado** (`@media`, `index.html:64-66`) — verificado en CSSOM.
- [x] Contraste: `--ink-faint` ahora **4.84:1** ✓ AA (era 3.48); ver eje 05.

## I. Microcopy e i18n

- [x] Copy en español, sin restos en inglés.
- [x] Mensajes de estado claros.
- [~] **`setLocale("es")`** presente (`main.ts:11`) → mecanismo correcto para tooltips ArcGIS; **no confirmé visualmente** cada tooltip en español (ver H2).
- [x] Censo con separador de miles (es-CO).

---

## Hallazgos

| # | Sev | Ubicación (archivo:línea) | Hallazgo | Recomendación |
|---|-----|---------------------------|----------|---------------|
| 1 | 🟡 | móvil real (no cubierto) | Las correcciones de responsive (hoja inferior, buscador, safe-area, leyenda reposicionada) están en el CSS y parsean, pero **no se pudieron renderizar a 390/360px** (la ventana del navegador no bajó de ~1920px de viewport). Falta confirmar en dispositivo: que el panel-hoja, la leyenda y el popup no se solapen, y el FPS de los 13.485 puntos (TU7). | Probar en un teléfono real o con emulación de DevTools (no solo resize de ventana): verificar hoja inferior, leyenda, popup y FPS de "Puestos". |
| 2 | 🟡 | `main.ts:11` (`setLocale`) | `setLocale("es")` es el mecanismo correcto, pero **no confirmé visualmente** que los tooltips de zoom/home/search aparezcan en español (requiere hover en vivo). | Confirmar en vivo los tooltips; si siguen en inglés, revisar carga del bundle de locale del SDK. |

**Resumen del eje:** **aprobado en escritorio.** Toda la lista de R1 (móvil, a11y, i18n, estado del toggle, homónimos, popup oscuro) está corregida y, donde fue posible, verificada en vivo. Solo resta una **pasada en dispositivo móvil real** (H1) para cerrar el responsive con certeza.
