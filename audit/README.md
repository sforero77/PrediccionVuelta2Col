# Auditoría — Visor Balotaje 2026 (GeoAI LATAM)

Auditoría integral de la aplicación de pronóstico territorial del balotaje presidencial
Colombia 2026 (De la Espriella vs. Cepeda). Cinco ejes, una plantilla de checklist por eje.

> **Cómo usar:** cada `.md` es una plantilla. Recorre los checkboxes, marca `[x]` lo que
> cumple, deja `[ ]` lo que falla o no aplica, y registra hallazgos en la tabla del final de
> cada documento con su severidad. **Nada se da por bueno sin verificar contra el código/dato.**

## Ejes

| # | Auditoría | Pregunta que responde | Archivo |
|---|-----------|------------------------|---------|
| 1 | **Temática** | ¿El contenido, narrativa y mensaje son coherentes, honestos y completos? | [01_auditoria_tematica.md](01_auditoria_tematica.md) |
| 2 | **Estadística** | ¿Los números mostrados, bandas e incertidumbre son correctos y bien comunicados? | [02_auditoria_estadistica.md](02_auditoria_estadistica.md) |
| 3 | **Metodológica** | ¿La cadena dato→modelo→mapa respeta el protocolo declarado y es reproducible? | [03_auditoria_metodologica.md](03_auditoria_metodologica.md) |
| 4 | **UX / UI** | ¿La interfaz es usable, accesible, responsiva y clara en todos los flujos? | [04_auditoria_ux_ui.md](04_auditoria_ux_ui.md) |
| 5 | **Color y visual** | ¿La paleta, el coroplético y la jerarquía visual son legibles, accesibles y consistentes? | [05_auditoria_color_visual.md](05_auditoria_color_visual.md) |

## Alcance (qué se audita)

- `web/index.html` — explorador de mapa (panel + 4 vistas).
- `web/historia.html` + `web/src/historia.ts` — scrollytelling del proceso.
- `web/src/capa.ts` — capas GeoJSON y renderers (paletas de los mapas).
- `web/src/popup.ts` — popup por municipio (gráfica 1ª/2ª vuelta + banda).
- `web/src/main.ts` — lógica del panel, resumen nacional, toggles.
- `web/public/data/*.geojson|json` — datos que alimentan la UI.
- Coherencia con `docs/`, `reportes/` y `README.md` (la fuente de verdad metodológica).

## Convención de severidad

| Nivel | Criterio | Acción |
|-------|----------|--------|
| 🔴 **Crítico** | Engaña al lector, dato incorrecto, inaccesible para un grupo, roto | Bloquea publicación |
| 🟠 **Mayor** | Distorsiona la lectura o degrada seriamente la experiencia | Corregir antes de publicar |
| 🟡 **Menor** | Fricción o inconsistencia, no engaña | Backlog |
| 🔵 **Mejora** | Oportunidad, no defecto | Opcional |

## Estado global

> Auditoría ejecutada el **2026-06-09** contra el código (`web/`), los datos servidos
> (`web/public/data/`, verificados con Python), **el visor en vivo (localhost:5174, Chrome)** y
> los reportes/ADR como fuente de verdad.

| Eje | Revisado | 🔴 | 🟠 | 🟡 | 🔵 | Veredicto |
|-----|:--------:|:--:|:--:|:--:|:--:|-----------|
| Temática | ☑ | 1 | 2 | 3 | 2 | 🔴 **Bloquea** — contradicción 56.4% vs 52% en panel |
| Estadística | ☑ | 2 | 2 | 4 | 0 | 🔴 **Bloquea** — 2 features fantasma + media nacional mal calculada |
| Metodológica | ☑ | 1 | 2 | 3 | 0 | 🔴 **Bloquea** — framing prohibido + consulado colado |
| UX / UI | ☑ | 0 | 2 | 6 | 1 | 🟠 Corregir antes de publicar — móvil no resuelto (verificado) |
| Color y visual | ☑ | 0 | 0 | 4 | 3 | 🟡 Pulido — popup verificado OK en navegador |
| **Total** | | **4** | **8** | **20** | **6** | |

### Top 5 bloqueantes (🔴) — orden de arreglo sugerido

1. **Banda [37,67] ≠ reporte [37,63]** (temática H3 / estadística H3 / metodológica H3). Aparece en
   `index.html`, `historia.html`, `main.ts`, `web/README.md`, `docs/limites_publicos.md`, `README.md`.
   El upper 67 no es trazable a `reportes/fase5_6_pronostico.md` (IC95% 37.4–63.4). Reconciliar a una sola fuente.
2. **"Cuota media 56.4%" contradice el veredicto ~52%** (`main.ts:50`): es el promedio **simple** de
   municipios; usar el ponderado por votantes (52.6%) o etiquetarlo. Mina el mensaje central de empate.
3. **2 features fantasma** en el GeoJSON (`cod_mpio:"empty"` y `88540 CONSULADOS`, todo `null`): excluir del
   export; el conteo correcto es **1.184**, no 1.186.
4. **Abstención llamada "tercer competidor"** (`main.ts:19`): framing **PROHIBIDO** por `AGENT.md:28`.
   Reescribir a "participación/legitimidad (descriptivo)". Además "~46%" debe ser ~42% (nacional ponderado).
5. **Subtítulo "inferencia ecológica"** (`index.html:67`) sugiere que el pronóstico 2026 es EI; en realidad es
   matriz histórica asumida × R1. Reformular para no romper la arquitectura de dos capas.

### Verificación en navegador (2026-06-09, Chrome @ localhost:5174)

- ✅ **Popup oscuro y legible** (eje 05-H1 **descartado**): fondo real `#2b2b2b`; contrastes 5.5–11:1.
- ✅ **Sin errores de consola** (solo Vite + Calcite 5.1.0).
- ✅ **13.485 puntos cargan sin congelar en desktop** (~3 s); pendiente solo móvil/equipos modestos.
- ✅ **Móvil no resuelto, confirmado** (eje 04-H1/H2): 0 media queries; a 360px panel = 94%, buscador colapsa.
- ✅ **Mapa y coroplético correctos** (rojo interior / azul Pacífico-sur / crema empate); el negro inicial era latencia de tiles.
- 🆕 **Nuevo hallazgo en vivo** (eje 02-H8): el popup dice "Carrera **holgada**" y "**muy cerca**" a la vez (BELLO 63%).
- ⏳ Pendiente (requiere dispositivo/herramienta específica): **daltonismo** sobre la divergente rojo↔azul; **FPS de puestos en móvil real**.
