# Auditoría — Visor Balotaje 2026 (GeoAI LATAM) · Ronda 2 (post-fix)

Re-auditoría integral tras aplicar los fixes de la ronda 1 (ver `reportes/fase7_visualizacion.md`).
Cinco ejes, una plantilla de checklist por eje. Objetivo doble: **confirmar que las correcciones
se sostienen** y **cazar regresiones** o hallazgos nuevos.

> **Cómo usar:** cada `.md` es una plantilla en blanco. Recorre los checkboxes con la app enfrente,
> marca `[x]` lo que cumple, deja `[ ]` lo que falla, `[~]` lo parcial. Registra hallazgos en la
> tabla del final con su severidad. **Nada se da por bueno sin verificar contra el código/dato.**
>
> La ronda 1 (con hallazgos diligenciados) está en el commit anterior: `git show HEAD~1:audit/01_auditoria_tematica.md` (etc.).

## Ejes

| # | Auditoría | Pregunta que responde | Archivo |
|---|-----------|------------------------|---------|
| 1 | **Temática** | ¿El contenido, narrativa y mensaje son coherentes, honestos y completos? | [01_auditoria_tematica.md](01_auditoria_tematica.md) |
| 2 | **Estadística** | ¿Los números mostrados, bandas e incertidumbre son correctos y bien comunicados? | [02_auditoria_estadistica.md](02_auditoria_estadistica.md) |
| 3 | **Metodológica** | ¿La cadena dato→modelo→mapa respeta el protocolo declarado y es reproducible? | [03_auditoria_metodologica.md](03_auditoria_metodologica.md) |
| 4 | **UX / UI** | ¿La interfaz es usable, accesible, responsiva y clara en todos los flujos? | [04_auditoria_ux_ui.md](04_auditoria_ux_ui.md) |
| 5 | **Color y visual** | ¿La paleta, el coroplético y la jerarquía visual son legibles, accesibles y consistentes? | [05_auditoria_color_visual.md](05_auditoria_color_visual.md) |

## Estado de referencia post-fix (lo que la UI DEBE mostrar ahora)

| Cifra / hecho | Valor esperado | Fuente |
|---|---|---|
| Punto nacional | **50.2%** (mediana CV, corregido por sesgo) | `reportes/fase5_6_pronostico.md:32` |
| Banda 95% | **[37%, 63%]** | `fase5_6_pronostico.md:32` |
| P(victoria) | **51% / 49%** | `fase5_6_pronostico.md` |
| Municipios en el GeoJSON | **1.121** (sin exterior/`CONSULADOS`) | `web_data.py` filtro |
| Abstención nacional | **~42%** (ponderada por censo), **sin** "tercer competidor" | `AGENT.md:28` |
| Método 2026 | matriz histórica × R1 (**no** inferencia ecológica) | `AGENT.md` |
| Motor desplegado | parsimonioso (`pred_esp_r2`) | `web/README.md` |
| `--ink-faint` | `#847e71` (AA 4.84:1) | `index.html`/`historia.html` |

## Alcance (qué se audita)

`web/index.html`, `web/historia.html`, `web/src/{main,capa,popup,historia}.ts`, `web/src/paleta.ts`,
`web/public/data/*`, en coherencia con `docs/`, `reportes/` y los `README.md`.

## Convención de severidad

| Nivel | Criterio | Acción |
|-------|----------|--------|
| 🔴 **Crítico** | Engaña al lector, dato incorrecto, inaccesible para un grupo, roto | Bloquea publicación |
| 🟠 **Mayor** | Distorsiona la lectura o degrada seriamente la experiencia | Corregir antes de publicar |
| 🟡 **Menor** | Fricción o inconsistencia, no engaña | Backlog |
| 🔵 **Mejora** | Oportunidad, no defecto | Opcional |

## Estado global

> Re-auditoría ejecutada el **2026-06-09** contra el código, los datos servidos (Python sobre el
> GeoJSON) y **el visor en vivo (localhost:5174, Chrome)**. De los **34 hallazgos de la ronda 1
> (4 🔴, 8 🟠, 17 🟡, 5 🔵), prácticamente todos están corregidos y verificados.** Aparece **1
> hallazgo nuevo bloqueante** introducido por la regeneración de datos (bytes nulos).

| Eje | Revisado | 🔴 | 🟠 | 🟡 | 🔵 | Veredicto |
|-----|:--------:|:--:|:--:|:--:|:--:|-----------|
| Temática | ☑ | 0 | 0 | 2 | 1 | ✅ Aprobado — solo pendientes editoriales (URL repo, fuente cifras) |
| Estadística | ☑ | 1 | 0 | 1 | 2 | 🔴 **Bloquea** — GeoJSON con relleno de bytes nulos (producción) |
| Metodológica | ☑ | 1 | 0 | 2 | 0 | 🔴 **Bloquea** — mismo artefacto corrupto (espejo de 02-H1) |
| UX / UI | ☑ | 0 | 0 | 2 | 0 | ✅ Aprobado en desktop — falta prueba en móvil real |
| Color y visual | ☑ | 0 | 0 | 0 | 2 | ✅ Aprobado — 2 pulidos cosméticos |
| **Total** | | **2** | **0** | **7** | **5** | |

> Los dos 🔴 son **la misma causa raíz** (un único bloqueante real): la regeneración del GeoJSON
> dejó **429.469 bytes nulos** (`\x00`) de relleno en `public/data` **y** `dist/data`. Vite lo
> tolera (el visor funciona en vivo), pero un host estático serviría el archivo corrupto y
> `JSON.parse` fallaría → mapa roto en producción. **Es el único cambio bloqueante antes de desplegar.**

### Veredicto de la re-auditoría

Los fixes de la ronda 1 son **sólidos y trazables**, y se verificaron en el navegador:

- ✅ Cifras reconciliadas al reporte: **50.2% / [37,63] / P 51%** en todas las superficies (0 restos de `[37,67]` ni `56.4%`).
- ✅ **1.121 municipios** sin exterior/`CONSULADOS`/fantasmas (las ~65 entradas de exterior eran las que inflaban el promedio).
- ✅ Abstención sin "tercer competidor"; subtítulo "matriz × R1" (no EI); paso 04 aclara n=2 vs n=4.
- ✅ Popup coherente: `comp` deriva de la banda → "incierta (la banda cruza el 50%)" en vez de "holgada" (verificado en BELLO).
- ✅ Móvil (media query + buscador acotado + safe-area), a11y (ARIA, reduced-motion, contraste AA), i18n (locale es) — en CSS/código.
- ✅ Popup oscuro y legible (`#2b2b2b`, contrastes 4.7–11:1), orientación de barras unificada, favicon, paleta centralizada en `paleta.ts`.
- ✅ Existe `reportes/fase7_visualizacion.md` y cierra la compuerta de Fase 7.

**Único bloqueante:** corregir el writer de `web_data.py` para que el GeoJSON no quede con relleno de bytes nulos, regenerar `public/`+`dist/`, y añadir un check de integridad a la compuerta. Tras eso, el visor queda apto para publicar (pendiente la pasada en dispositivo móvil real y confirmar la URL del repo).

### Verificado en navegador (2026-06-09)

- ✅ Capa carga `loaded`, **1.121 features**, extent cubre toda Colombia; mapa renderiza completo (el negro inicial es latencia de tiles).
- ✅ Sin errores de consola (solo Vite + Calcite 5.1.0).
- ✅ Panel en vivo: "Mediana 50.2% · P 51% vs 49% · [37,63]"; resumen "728 de 1121 · municipios ≠ votos".
- ✅ Popup BELLO: "incierta (la banda cruza el 50%)" + "muy cerca" (coherentes); fondo `#2b2b2b`.
- ✅ `matchMedia`/CSSOM: media queries `max-width:640px` y `prefers-reduced-motion` presentes; favicon presente.
- ⏳ Pendiente (requiere dispositivo): render móvil real y FPS de los 13.485 puntos; simulador de daltonismo.
