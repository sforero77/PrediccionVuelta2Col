# 05 · Auditoría de color y diseño visual

> **Objetivo:** verificar que la paleta, los coropléticos, la tipografía y la jerarquía visual
> son **legibles, accesibles y consistentes** — que el color *significa* lo correcto y que la
> regla editorial "el color vive en los mapas, no en la UI" se sostiene.

**Superficie:** variables CSS de `index.html` y `historia.html`, renderers de `capa.ts`,
colores del popup en `popup.ts`.

> **Estado:** ✅ revisado; contrastes calculados (WCAG) **y verificados en navegador**. **0 🟠 · 4 🟡 · 3 🔵.**
> Semántica de color correcta y consistente. El riesgo del popup quedó **descartado en vivo**:
> el popup hereda el tema oscuro (`#2b2b2b`) y el texto es legible (ver H1).

### Paleta declarada (referencia)

| Rol | Token | Valor | Uso |
|-----|-------|-------|-----|
| Fondo | `--bg` | `#0d0c0b` | base oscura |
| Panel | `--panel` / `--panel-2` | `#15140f` / `#1c1a15` | superficies |
| Tinta | `--ink` / `--ink-dim` / `--ink-faint` | `#f3efe7` / `#a7a195` / `#6c675d` | texto |
| Derecha (De la Espriella) | `--der` | `#c0392b` (UI) · `#b2182b` (mapa fuerte) · `#ef8a62` (mapa medio) | candidato |
| Izquierda (Cepeda) | `--izq` | `#2166ac` (UI/mapa fuerte) · `#67a9cf`/`#92c5de` (medio) | candidato |
| Neutral/empate | `--neutral` | `#8a857a` · `#ede9e0`/`#edded0` (empate mapa) | zona reñida |
| Paloma / Fajardo | — | `#9b59b6` / `#8a857a` | candidatos 1ª vuelta (popup) |

---

## A. Semántica del color (significado)

- [x] **Rojo = De la Espriella, azul = Cepeda** consistente en mapa (`capa.ts`), popup (`popup.ts:5`), barra del veredicto e historia.
- [x] El crema/neutro marca empate y se lee como "ni uno ni otro" (`capa.ts:18` empate `#ede9e0`).
- [x] La divergente del pronóstico está **centrada en 50%** (cortes 42/48/52/58), no en la media de los datos (que sería ~56%).
- [x] Abstención (amarillo→marrón secuencial, `capa.ts:48-58`) claramente distinta de rojo/azul.
- [x] Clusters evocan su lean (azul Cepeda, rojo Espriella, morado "derecha eliminada") sin contradecir la semántica.
- [x] Paloma (morado `#9b59b6`) y Fajardo (gris `#8a857a`) no chocan con der/izq de la 2ª vuelta.
- [x] Rojo/azul = identidad partidista, no bueno/malo (neutral editorialmente).

## B. Accesibilidad del color (daltonismo y contraste)

- [~] Divergente **rojo↔azul** es razonablemente segura en deuteranopia/protanopia (el problema es rojo-verde), **pero no se verificó con simulador**; los dos azules medios (`#67a9cf` vs empate crema) pueden acercarse en visión reducida.
- [x] La info del coroplético **no depende solo del color**: leyenda textual con rangos (`capa.ts` labels).
- [ ] Contraste texto/fondo (calculado):
  - [x] `--ink #f3efe7` / `--bg` = **17.0:1** ✓ AA.
  - [x] `--ink-dim #a7a195` / `--panel` = **7.2:1** ✓ AA.
  - [ ] `--ink-faint #6c675d` / `--bg` = **3.48:1** → solo AA-large; **falla AA** en kickers/labels de 10–11px (ver H2).
- [x] Texto blanco sobre barras de candidato: `#fff`/`--der` = 5.4:1, `#fff`/`--izq` = 5.9:1, `#fff`/`#b2182b` = 6.9:1 ✓.
- [x] **Popup verificado en navegador:** fondo real `#2b2b2b` (Calcite dark). Contrastes medidos en vivo: cuerpo `#e6e2da` = **11.0:1**, `#cbb` = **7.7:1**, `#a7a195` = **5.5:1** ✓ AA; solo los rótulos mono de 9.5px `#8b857a` = **3.87:1** quedan AA-large (ver H1).
- [x] Crema de empate sin texto encima en el mapa (no aplica).
- [x] Bordes de municipio (`rgba(13,12,11,.5) w.3`, `capa.ts:9`) visibles sin saturar.

## C. Coropléticos legibles (`capa.ts`)

- [x] Los 5 escalones del pronóstico son distinguibles sobre el basemap oscuro (azul fuerte/azul claro/crema/naranja/rojo).
- [x] Opacidades .7–.9 dejan ver el contexto sin lavar el color.
- [x] Rampa de abstención **monótona en luminosidad** (claro→oscuro = más abstención).
- [x] Sin "rebote" de saturación en la rampa.
- [x] `defaultSymbol` gris `[120,120,120]` distinguible del crema de empate y de la rampa de abstención.
- [x] La leyenda refleja los colores/cortes del renderer activo (arcgis-legend dinámica).
- [~] El divergente medio (`#ef8a62` / `#67a9cf`) vs el empate crema (`#ede9e0`) se distinguen, pero el azul claro `#67a9cf` y el crema pueden confundirse en el borde 48% sobre basemap oscuro — **verificar en vivo**.

## D. Consistencia entre superficies

- [x] Hex de candidato coinciden: CSS `--der #c0392b`/`--izq #2166ac` = popup `#c0392b`/`#2166ac`; mapa fuerte `#b2182b`/`#2166ac`.
- [ ] **Orientación inconsistente de las barras divididas:** el veredicto (`index.html:31`) pone **Cepeda(azul) a la izquierda, Espriella(rojo) a la derecha** (eje político), mientras el popup (`popup.ts:47-48`) y las matrices de historia (`historia.html:43-44`) ponen **Espriella(rojo) a la izquierda**. Direcciones opuestas (ver H3).
- [~] La barra del veredicto usa neutral en **47–53%** (`index.html:31`) mientras el mapa define empate en **48–52%** — bandas distintas para el mismo concepto (ver H5).
- [x] `historia.html` reutiliza los tokens `--der`/`--izq`/`--neutral` (`:12`), sin paleta paralela.
- [x] La barra de progreso (gradiente izq→neutral→der, `historia.html:17`) refuerza la narrativa sin colores nuevos.
- [~] Tokens definidos una vez en `:root`, **pero** los hex del mapa (`178,24,43`…) y del popup (`#c0392b`…) están sueltos en TS, no derivados de los tokens CSS → riesgo de divergencia futura (ver H4).

## E. Tipografía y jerarquía

- [x] 3 familias con rol claro: **Fraunces** (display), **Schibsted Grotesk** (cuerpo/UI), **IBM Plex Mono** (cifras/labels).
- [x] Cifras clave usan mono / `tabular-nums` (popup `font-variant-numeric:tabular-nums`, `popup.ts:23`).
- [~] Escala distinta entre páginas (index h1 34px vs historia hero clamp 40–76px) — justificable por contexto (panel vs portada).
- [x] Line-height cómodo (cuerpo ~1.5–1.7).
- [x] `letter-spacing` en uppercase/kickers adecuado.
- [~] Pesos: index carga Fraunces 400/600/700; historia añade **itálica 500** (`historia.html:9`) que no se observa usada — peso cargado de más (menor).
- [x] Jerarquía de tamaños distingue veredicto > secciones > cuerpo > labels.

## F. Regla editorial y estética

- [x] **"El color vive en los mapas":** la UI es oscura/neutra; el color saturado se reserva al dato geográfico. Sin acentos decorativos compitiendo.
- [x] `calcite-mode-dark` aplicado al `<body>` (`index.html:54`); overrides `--calcite-*` en la leyenda (`index.html:51`).
- [x] Leyenda con fondo transparente y texto `--ink-dim` (`index.html:51`).
- [x] Sombras/bordes (`--line`, `--shadow`) dan profundidad sin ruido.
- [x] Espaciado consistente entre panel, tarjetas y leyenda.
- [x] Conjunto editorial y sobrio, coherente con GeoAI LATAM; sin "aesthetic AI genérico".

## G. Estados visuales y detalle

- [x] Hover/active de botones de vista claros (`.vbtn:hover`, `.vbtn.on`, `index.html:39-40`).
- [x] El `bloom`+`drop-shadow` del toggle de empates resalta sin saturar (`main.ts:64`).
- [x] `excludedEffect` (opacity 28% + grayscale 70%) atenúa sin borrar (`main.ts:65`).
- [ ] `rise`/`pulse` y transiciones **no respetan `prefers-reduced-motion`** (ver eje 04-H8).
- [x] `::selection` (tinta/fondo invertido) legible (`index.html:19`).
- [ ] **Sin favicon** en ninguna de las dos páginas (no hay `<link rel="icon">`); el título de pestaña sí está correcto en ambas (ver H6).

---

## Hallazgos

| # | Sev | Ubicación (archivo:línea) | Hallazgo | Recomendación |
|---|-----|---------------------------|----------|---------------|
| 1 | 🟡 ✅ | `popup.ts:5,14,23,58` | **VERIFICADO EN NAVEGADOR — riesgo descartado.** El popup hereda `calcite-mode-dark` (fondo real `#2b2b2b`); contrastes medidos en vivo: cuerpo `#e6e2da` **11.0:1**, `#cbb` **7.7:1**, `#a7a195` **5.5:1** ✓ AA. **Residual menor:** los rótulos mono de 9.5px `#8b857a` = **3.87:1** (solo AA-large). | Sin acción de bloqueo. Opcional: subir los rótulos del popup a ≥4.5:1 o ≥11px. Documentar la dependencia del modo oscuro por si se cambia el basemap/tema. |
| 2 | 🟡 | `index.html:24,29,50`; token `--ink-faint` | `--ink-faint #6c675d` sobre `--bg` = **3.48:1**: pasa solo como texto grande, pero se usa en kickers/labels de 10–11px → **falla AA**. | Aclarar el token a ≥4.5:1 (p. ej. `#7d776b`+) para textos < 18px, o subir el tamaño/peso de esos labels. |
| 3 | 🟡 | `index.html:31` vs `popup.ts:47-48` / `historia.html:43-44` | Las barras divididas apuntan en **direcciones opuestas**: veredicto = Cepeda·izquierda / Espriella·derecha; popup y matrices = Espriella·izquierda. Un lector que compare puede invertir la lectura. | Unificar la orientación (sugerido: rojo siempre a la izquierda **o** mantener el eje político izq→der en todas), y rotular los extremos. |
| 4 | 🔵 | `capa.ts`, `popup.ts:5` (hex sueltos) | Los colores de candidato del mapa/popup están hardcodeados como hex/RGB en TS, no derivados de los tokens `--der`/`--izq`. El rojo UI `#c0392b` ya difiere del rojo mapa `#b2182b`. | Centralizar la paleta en un único módulo (constantes TS) e importarla en CSS y renderers, para que no diverjan. |
| 5 | 🔵 | `index.html:31` vs `capa.ts:18` | La barra del veredicto marca neutral en **47–53%**; el mapa define empate en **48–52%**. Bandas distintas para el mismo "empate". | Igualar la zona neutral de la barra al 48–52% del coroplético. |
| 6 | 🟡 | `index.html`, `historia.html` (`<head>`) | **No hay favicon** declarado en ninguna página. | Añadir `<link rel="icon">` con el isotipo de GeoAI LATAM en ambas. |
| 7 | 🔵 | `historia.html:9` | Se carga la itálica de Fraunces (peso 500) que no se observa usada → bytes de fuente de más. | Quitar el axis itálico del `<link>` si no se usa. |

**Resumen del eje:** la semántica del color es correcta, consistente y editorialmente disciplinada; los coropléticos son legibles y la divergente está bien centrada en 50% (verificado en vivo: rojo interior, azul Pacífico/sur, crema empate). El temido riesgo del popup **quedó descartado en navegador** (fondo oscuro, texto legible). Solo restan pulidos: contraste de `--ink-faint` y de los rótulos del popup en texto pequeño, orientación de barras divididas, favicon ausente.
