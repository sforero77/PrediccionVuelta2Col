# 05 · Auditoría de color y diseño visual · Ronda 2 (post-fix)

> **Objetivo:** verificar que la paleta, los coropléticos, la tipografía y la jerarquía visual son
> legibles, accesibles y consistentes. Foco: confirmar los fixes de contraste/orientación/paleta.

**Superficie:** variables CSS de `index.html` y `historia.html`, `web/src/paleta.ts`,
renderers de `capa.ts`, colores del popup en `popup.ts`.

> **Estado R2:** ✅ revisado, contrastes recalculados **y verificado en navegador**.
> **0 🔴 · 0 🟠 · 0 🟡 · 2 🔵.** Todo lo de R1 está corregido: paleta centralizada, orientación
> unificada, contrastes AA, favicon, itálica eliminada. Solo quedan 2 pulidos cosméticos.

### Paleta declarada (post-fix · referencia)

| Rol | Token / fuente | Valor |
|-----|-----------|-------|
| Fondo | `--bg` | `#0d0c0b` |
| Tinta | `--ink` / `--ink-dim` / `--ink-faint` | `#f3efe7` / `#a7a195` / **`#847e71`** (AA 4.84:1) |
| Derecha (Espriella) | `--der` / `DIVERG.derFuerte` / `DIVERG.derMedio` | `#c0392b` / `#b2182b` / `#ef8a62` |
| Izquierda (Cepeda) | `--izq` / `DIVERG.izqFuerte` / `DIVERG.izqMedio` | `#2166ac` / `#2166ac` / `#67a9cf` |
| Empate | `DIVERG.empate` / `--neutral` | `#ede9e0` / `#8a857a` |
| Rótulos popup | (popup.ts) | `#9a948a` |
| Fuente única | `web/src/paleta.ts` | `COLOR` + `DIVERG` |

---

## A. Semántica del color

- [x] **Rojo = De la Espriella, azul = Cepeda** consistente en mapa, popup, veredicto e historia (verificado en vivo).
- [x] El crema/neutro marca empate y se lee como "ni uno ni otro".
- [x] La divergente está **centrada en 50%** (cortes 42/48/52/58, `capa.ts`).
- [x] Abstención (amarillo→marrón) claramente distinta de rojo/azul.
- [x] Clusters evocan su lean sin contradecir la semántica.
- [x] Paloma (morado `#9b59b6`) y Fajardo (gris) no chocan con der/izq (verificado en popup BELLO).
- [x] Rojo/azul = identidad partidista, no bueno/malo.

## B. Accesibilidad del color (contraste y daltonismo)

- [~] Divergente rojo↔azul: razonablemente segura en deutan/protan; **simulador no ejecutado** (ver H1).
- [x] La info del coroplético no depende solo del color (leyenda textual + etiquetas).
- [x] `--ink #f3efe7` / `--bg` = **17.0:1** ✓ AA.
- [x] `--ink-dim #a7a195` / `--panel` = **7.2:1** ✓ AA.
- [x] **`--ink-faint #847e71` / `--bg` = 4.84:1** ✓ AA (era 3.48; corregido). Sobre `--panel` = 4.57:1 ✓.
- [x] Texto blanco sobre barras: `#fff`/`--der` 5.4:1, `#fff`/`--izq` 5.9:1 ✓.
- [x] **Rótulos popup `#9a948a` / `#2b2b2b` = 4.7:1** ✓ AA (era 3.87; corregido) — medido en vivo.
- [x] Bordes de municipio (`rgba(13,12,11,.5)`) visibles sin saturar.

## C. Coropléticos legibles (`capa.ts` + `paleta.ts`)

- [x] Los 5 escalones son distinguibles sobre el basemap oscuro (verificado en el mapa renderizado).
- [x] Opacidades .7–.9 dejan ver el contexto.
- [x] Rampa de abstención monótona en luminosidad.
- [x] `defaultSymbol` gris distinguible del crema de empate.
- [~] La leyenda refleja los cortes del renderer activo, **pero muestra una clase "others" vacía** (el `defaultSymbol` que ninguna feature usa) (ver H2 / 02-H3).
- [x] El azul medio (`#67a9cf`) y el crema de empate se distinguen (verificado en el mapa).

## D. Consistencia entre superficies

- [x] Los colores de candidato salen de **`paleta.ts`** (`COLOR`/`DIVERG`) (`capa.ts:8`, `popup.ts:4`) — centralizado.
- [x] **Orientación unificada:** rojo/Espriella a la izquierda en veredicto (`index.html:33`), popup (`popup.ts:46`) y matrices (`historia.html:44`, `.mr` der izquierda) — verificado en vivo, ya no se contradicen.
- [x] La barra del veredicto usa neutral en **48–52%** (`index.html:33`), igual que el coroplético — corregido.
- [x] `historia.html` reutiliza los tokens, sin paleta paralela.
- [x] La barra de progreso usa el mismo gradiente.

## E. Tipografía y jerarquía

- [x] 3 familias con rol claro (Fraunces / Schibsted Grotesk / IBM Plex Mono).
- [x] Cifras clave con `tabular-nums` (popup).
- [~] Escala distinta entre páginas (index h1 34px / 28px móvil vs hero historia) — justificada por contexto.
- [x] Line-height cómodo.
- [x] **Itálica Fraunces eliminada** en ambas páginas (grep = 0) — corregido.
- [x] Jerarquía de tamaños clara.

## F. Regla editorial y estética

- [x] **"El color vive en los mapas":** UI oscura/neutra; color saturado reservado al dato.
- [x] `calcite-mode-dark` aplicado; **el popup hereda el tema oscuro** (verificado: fondo `#2b2b2b`).
- [x] Leyenda con fondo transparente y texto `--ink-dim`.
- [x] Sombras/bordes dan profundidad sin ruido.
- [x] Espaciado consistente.
- [x] Conjunto editorial y sobrio.

## G. Estados visuales y detalle

- [x] Hover/active de botones de vista claros.
- [x] `bloom`+`drop-shadow` del toggle resalta sin saturar.
- [x] `excludedEffect` atenúa sin borrar.
- [x] Animaciones respetan `prefers-reduced-motion` (`@media`, verificado en CSSOM).
- [x] `::selection` legible.
- [x] **Favicon presente en ambas páginas** (`grep rel=icon` = 1 en index y en historia); títulos de pestaña correctos.

---

## Hallazgos

| # | Sev | Ubicación (archivo:línea) | Hallazgo | Recomendación |
|---|-----|---------------------------|----------|---------------|
| 1 | 🔵 | divergente rojo↔azul (no cubierto) | No se ejecutó un **simulador de daltonismo** sobre el coroplético. Rojo-azul suele ser seguro (el problema es rojo-verde), pero el azul medio `#67a9cf` vs el crema de empate en el borde 48% conviene confirmarlo. | Pasar un simulador deutan/protan (Coblis/DevTools) sobre las 4 vistas. |
| 2 | 🔵 | `capa.ts:15` (leyenda) | La leyenda muestra una entrada **"others"** (el `defaultSymbol` gris) que ninguna feature usa tras filtrar a 1.121. Cosmético (espejo de 02-H3). | Quitar `defaultSymbol` o desactivar su entrada en la leyenda. |

**Resumen del eje:** **aprobado.** Todos los hallazgos de R1 (popup, contraste `--ink-faint`/rótulos, orientación de barras, zona de empate, paleta centralizada, favicon, itálica) están corregidos y verificados en navegador. Solo restan 2 pulidos cosméticos sin impacto en la lectura.
