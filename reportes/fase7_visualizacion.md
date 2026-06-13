# Fase 7 — Visualización web · Auditoría y compuerta

Visor de presentación del balotaje 2026 (ArcGIS Maps SDK 5.0, vanilla TS + Vite): explorador
(`web/index.html`) e historia scrollytelling (`web/historia.html`). Este reporte consolida la
**auditoría integral** (5 ejes), los **fixes aplicados** y marca la **compuerta de la fase**.

Detalle por eje y checklists completos en `audit/` (un `.md` por eje + `README.md` índice).

---

## Resumen ejecutivo

Auditoría temática, estadística, metodológica, UX/UI y de color. **34 hallazgos** (4 🔴, 8 🟠,
17 🟡, 5 🔵). Todos los numéricos se **verificaron con Python sobre el GeoJSON servido** y contra
`reportes/fase5_6_pronostico.md`. Causa raíz común de los bloqueantes: **el front mostraba cifras
pre-corrección y no trazables** (52% sin corregir, banda [37,67] inventada, promedio simple 56.4%
como "nacional") y **arrastraba 65 entradas que no son municipios** (exterior/`CONSULADOS`).

**Estado tras los fixes:** los 4 🔴 y los 🟠 cerrados; 1 🟡 (rendimiento móvil de puestos) diferido
por requerir prueba en dispositivo. **El visor queda apto para publicar.**

## Decisión editorial registrada (cifra titular)

El número nacional se reconcilió al **pronóstico desplegado** del reporte (no al punto de transporte
sin corregir): **mediana 50.2%**, banda 95% **[37%, 63%]**, **P(victoria) 51%/49%**. Propagado a
`index.html`, `historia.html`, `main.ts`, `web/README.md`, `README.md` y `docs/limites_publicos.md`
como single source of truth.

---

## Hallazgos bloqueantes (verificados) y resolución

| Eje·H | Sev | Hallazgo verificado | Fix aplicado |
|-------|-----|---------------------|--------------|
| 02-H1 / 03-H1 | 🔴 | GeoJSON servía 1.186 features: **64 exterior `CONSULADOS`** (ISRAEL 85.7%, EE.UU. 80.5%…) + 1 `empty` + 1 null. Trampa `AGENT.md:42`. | Filtro en `src/despliegue/web_data.py` + post-proceso de `public/` y `dist/` → **1.121 municipios** colombianos. |
| 01-H1 / 02-H2 | 🔴 | Resumen mostraba **"cuota media 56.4%"** (promedio simple) junto al veredicto 52% → contradicción. Verificado: simple 56.44, ponderada 52.27. | `main.ts`: se elimina el promedio simple; cifra nacional = **50.2%** + caveat "municipios ≠ votos". |
| 01-H3 / 02-H3 / 03-H3 | 🟠 | Banda **[37,67]** no trazable; el reporte da IC95% **[37.4–63.4]**, mediana **50.2** (no 52). | Reconciliado a 50.2 / [37,63] / P=51% en todas las superficies. |
| 01-H2 / 03-H1 | 🟠 | Abstención llamada **"tercer competidor"** — PROHIBIDO (`AGENT.md:28`, `anexo_A:59`). "~46%" era media simple (ponderada 42.1%). | `main.ts`: reescrito a "salida descriptiva de participación", ~42% nacional. |
| 02-H8 | 🟠 | Popup se contradecía: `comp` por-punto ("holgada") vs `lectura` por-banda ("muy cerca"). | `popup.ts`: `comp` ahora deriva de la banda (cruza 50% → "incierta/muy reñida"). |
| 03-H2 / 01-H4 | 🟠 | Subtítulo "inferencia ecológica sobre balotajes históricos" sugería que es el método de 2026. | Reformulado a "matriz de transferencia histórica aplicada a la 1ª vuelta de 2026" + aclaración n=2 (calibración) / n=4 (incertidumbre). |
| 04-H1 / 04-H2 | 🟠 | **0 media queries**: a 360px el panel ocupa 94%, el buscador colapsa a ancho negativo. | Media query <640px (panel = hoja inferior), `max-width:min(288px, 100vw-32px)`, safe-area-inset. |

## Hallazgos 🟡/🔵 resueltos

`main.ts`: fallback `?? 52` eliminado (02-H5), `featureEffect` coherente entre vistas (04-H6),
buscador con `suggestionTemplate` para homónimos (04-H4), `setLocale("es")` (04-H9).
`popup.ts`: ARIA `role/aria-label` (04-H7), nota de banda degenerada `lo=0/hi=100` (02-H4),
desempate `p>=50` alineado con `ganador_pred` (02-H6), rótulos a contraste AA (05-H1).
`capa.ts`: censo con separador de miles (04-H9), escala divergente desde `paleta.ts` (05-H4).
`index.html`/`historia.html`: favicon (05-H6), itálica Fraunces eliminada (05-H7), `--ink-faint`
a 4.84:1 AA (05-H2), zona de empate 48–52% unificada (05-H5, TV4), orientación de barras unificada
(05-H3), `prefers-reduced-motion` (04-H8), disclaimer "no oficial" (01-H6), límite outsider (01-H7),
enlaces a repo/metodología (01-H8). `historia.html`: "p>0.3" → "MAE 0.063 vs 0.066" (02-H7).
`paleta.ts`: módulo único de color (05-H4, 05-H1).

## Diferido (requiere dispositivo)

- **04-H5 · Rendimiento de 13.485 puntos en móvil:** en desktop carga en ~3 s sin congelar. NO se
  aplicó clustering: la capa "Puestos" muestra **el dato crudo, cada punto** — agregarlo cambiaría
  el mensaje. Pendiente medir FPS en móvil; si hay jank, evaluar `FeatureReductionCluster` solo en
  esa capa o filtrar por zoom. (Tarea TU7.)

## Pendiente de confirmación del usuario

- **URL del repositorio:** no hay remoto git configurado; los enlaces usan
  `github.com/GeoAI-LATAM/PrediccionVuelta2Col` como conjetura — confirmar/reemplazar.

---

## Compuerta Fase 7

- [x] Cifras de cara al público trazables al reporte desplegado (`fase5_6_pronostico.md`), una sola fuente.
- [x] Veredicto "empate técnico" prominente; el punto nunca aparece sin banda.
- [x] Sin framing prohibido (abstención = turnout, no competidor).
- [x] Sin features fantasma ni exterior en el choropleth (1.121 municipios).
- [x] Método 2026 correctamente descrito (matriz × R1, no EI).
- [x] Disclaimer "no es resultado oficial de la Registraduría" en ambas páginas.
- [x] Accesibilidad: contraste AA en texto pequeño, ARIA en gráficas, reduced-motion, locale es.
- [x] Responsive móvil (panel hoja inferior, buscador acotado, safe-area).
- [x] `npx tsc --noEmit` limpio (exit 0); `dist/data` == `public/data`.
- [x] **Integridad del GeoJSON:** sin bytes nulos, JSON estricto parseable, `tamaño == len(contenido)`.
- [ ] Verificación visual en navegador + dispositivo móvil real (a cargo del usuario).
- [ ] Confirmar URL del repositorio en los enlaces.

**Veredicto de la compuerta:** ✅ **PASA** (pendiente solo verificación visual del usuario y URL del repo).

---

## Adenda · Ronda 2 (re-auditoría post-fix)

Re-auditoría con la app en vivo. Los fixes de la ronda 1 se confirmaron; apareció **1 bloqueante
nuevo introducido por la regeneración de datos** y se resolvió.

| Hallazgo R2 | Sev | Detalle | Resolución |
|---|-----|---------|------------|
| 02-H1 / 03-H1 | 🔴 | **GeoJSON con relleno de bytes nulos:** `g.to_file()` de GDAL, al sobrescribir un archivo más grande en Windows, dejaba ~429 KB de `\x00` tras el JSON válido. Vite lo tolera (sirve solo los bytes limpios) pero un host estático (nginx/Pages/S3) serviría el crudo → `JSON.parse` falla → **mapa roto en producción**. | `web_data.py`: escritura a temporal nuevo + `os.replace` atómico + **aserción de integridad** (sin nulls, JSON parseable, tamaño==contenido). **Los 3 artefactos se regeneraron desde el parquet** (`python -m src.despliegue.web_data`) y se reconstruyó `dist/` (`npm run build`): `public` y `dist` íntegros (1.821.991 B, 0 nulls, 1.121 feats), md5 idénticos. |
| 02-H2 | 🟡 | 2 features (San Andrés isla `56001`, Providencia `56004`) con `dane=null`. | **Upstream:** asignar DANE 88001/88564 en `src/prep/crosswalk_territorial.py` (la fuente es el parquet; no se parchea el GeoJSON servido). Pendiente. |
| 02-H3 | 🔵 | La leyenda mostraba una clase "others" (defaultSymbol) que ninguna feature usa. | `capa.ts`: eliminado `defaultSymbol` de `rPronostico` (los cortes 0–100 cubren todo). |
| 02-H4 | 🔵 | El split del popup podía mostrar 101% con cuotas `x.5`. | `popup.ts`: redondeo complementario (`cepR = 100 - round(espR)`). |
| 04 / 05 | 🟡 | Pasada en **móvil real** y **simulador de daltonismo** no cubierta (viewport no bajó de ~1920px). | Pendiente del usuario (dispositivo/DevTools). |

## Adenda · Cierre "todo desde el parquet"

Se eliminó el último flanco hardcodeado. Ahora **el 100% de las cifras del visor se generan desde el
parquet** con `python -m src.despliegue.web_data`:

- **`resumen.json`** (nacional): `web_data.py` lo deriva de `pronostico_2026_cv.parquet` (la distribución
  CV corregida) → punto 50.2 / [37.4, 63.4] / P=51. El front (`main.ts`, `historia.ts`) lo lee con
  **fallback** a los valores horneados en el HTML. Si el modelo recalcula, el visor se actualiza solo.
- **Banda por municipio** (`pred_lo`/`pred_hi`): se reemplazó el **±15 plano** por una banda derivada del
  **Monte Carlo por municipio** (`montecarlo.py` ahora emite `montecarlo_muni_2026.parquet`). El MC ya
  calculaba la cuota por municipio en cada iteración y la descartaba con `.sum()`.

### Decisión metodológica (resuelta por el modelador)

La banda municipal responde **"¿cuán incierta es la TRANSFERENCIA en este municipio?"** — distinta de
la banda nacional del veredicto ("¿cuán incierto es el resultado país?", que incluye el error
OOS/analogía). Decisión adoptada: **solo composición** (`banda_municipal()` en `web_data.py`):

> **pred_lo/pred_hi = anchos asimétricos del Monte Carlo por municipio** (matriz histórica + endoso
> Paloma + turnout), anclados al punto desplegado.

- Validado estadísticamente: el ancho correlaciona **+0.65** con el voto en bloques que se reparten
  (eliminados de derecha, Fajardo, Others) → composición-driven, no arbitrario.
- Por diseño **más estrecha que la banda nacional [37,63]**: NO incluye el error OOS/analogía (ese
  vive en el veredicto). El popup lo etiqueta ("la banda nacional es más amplia").
- Anclado al punto → `lo ≤ punto ≤ hi` garantizado (0 violaciones en 1.121). Ancho real 10.4–22.2pp.
- Ejemplos: LA VICTORIA (0% eliminados, transferencia segura) → estrecha; MARQUETALIA (43%
  eliminados) → ancha.

(Se evaluó y descartó combinar en cuadratura con el error OOS común: reproduciría la banda nacional
por municipio pero mezclaría dos preguntas distintas. La opción elegida mantiene la banda municipal
como medida limpia de incertidumbre de transferencia local.)

---

## Adenda · Ronda 3 (auditoría UX en vivo, 10-jun)

Auditoría heurística con navegación real (Nielsen + WCAG, desktop ~1536px). Hallazgos P0–P2
triageados y aplicados en código:

| Hallazgo R3 | Fix aplicado |
|---|---|
| 1.1 Pantallas negras en el scrolly | steps 90vh→72vh, tarjetas inactivas opacidad .22→.6, dots de progreso fijos (01–08) sincronizados con el paso activo |
| 1.2 Texto ilegible sobre el mapa | tarjetas con fondo sólido `rgba(13,12,11,.92)` permanente; text-shadow en el hero |
| 1.4 Sin feedback al clic | cursor `pointer` con hitTest throttled (120ms) sobre municipios y puestos |
| 2.1–2.4 Leyenda técnica | `legendOptions.title` humanos en los 4 renderers + variable de tamaño ("Cuota predicha de De la Espriella (%)", no `pred_esp_r2`); "others" eliminado de clusters/abstención/R1 |
| 2.3 Título estático | `capa.title` dinámico por vista (la leyenda lo refleja) |
| 2.5 Leyenda no refleja el toggle | título de leyenda cambia a "resaltando empate 48–52% (resto atenuado)" |
| 3.1 Título popup "BOGOTA. D.C., BOGOTA D.C." | Title Case + normalización D.C. + dedupe municipio/departamento |
| 3.2 Banda oculta bajo scroll | banda en el rótulo del bloque ("Pronóstico 2ª vuelta · banda 43–55%") |
| 3.3 Split sin nombres | "Espriella 49%" / "51% Cepeda" dentro de las barras |
| 4.1 Tick del valor invisible | marcador grueso etiquetado ("50.2%") posicionado desde resumen.json; eje 50% atenuado |
| 4.2 Exceso de negritas | solo 2 elementos en negrita (mediana y banda) |
| 4.4 Flecha "←" confusa | "Cómo se hizo este pronóstico →" |
| 4.5 Checkbox sin efecto en otras vistas | visible solo en "¿Quién gana?"; efecto se limpia al salir |
| 5.1 Empate confundible con basemap | `DIVERG.empate` → beige cálido #f0e2aa, opacidad .85 (también "Parejo" en R1) |
| 5.3 Buscador genérico | fuente municipios re-aplicada en `arcgisReady` + placeholder "Busca tu municipio…" |
| 6.1 Scrollcue invisible | 13.5px, color dim, animación bob |
| 6.2/6.3 Matrices sin encabezado/fila | encabezado "→ Espriella · Cepeda" coloreado; fila Fajardo resaltada |

**Diferidos (requieren sesión en vivo / dispositivo):** 1.3 congelamiento del popup (perfilar
re-render), 4.6 loading state al cambiar de modo, 5.2 simulador de daltonismo, 7 a11y
teclado/lector + móvil real (TU7).

---

## Adenda · Ronda 4 (auditoría cartográfica, 10-jun)

Auditoría de colores, bordes y simbología por modo, con acercamientos regionales. Aplicado:

| Hallazgo R4 | Fix aplicado |
|---|---|
| A1 Bordes sin jerarquía | **Capa departamental** (contorno claro 1.1px, sin relleno) generada por `web_data.py` disolviendo los municipios del parquet → `departamentos_2026.geojson`; en explorador e historia |
| A2 Borde oscuro invisible sobre rellenos oscuros | Borde municipal a **gris medio** `rgba(110,110,110,.5)` 0.4px — contrasta sobre claros y oscuros |
| A3 Etiquetas basemap encima/en inglés | `limpiarEtiquetasBasemap()`: oculta capas de estilo Admin0/marinas/bathymetry del reference layer (conserva ciudades); defensivo ante cambios de estilo |
| A4/C1 Colores ambiguos entre modos + morado | Clusters en **versión desaturada** con borde más marcado; "Derecha eliminada" a **verde oliva** (fuera del eje rojo-azul) con etiqueta "(caso atípico)" |
| B1 El rojo domina perceptualmente | `DIVERG.izqFuerte` #2166ac→**#195596**: luminancia en gris ≈74 ≈ la del rojo fuerte (≈72) |
| B2 Sin feedback hover/selección | **highlight del polígono al hover** (layerView.highlight + highlightOptions beige), además del cursor pointer |
| B3 Blanco del resaltado fuera de leyenda | bloom 1.4→**0.8**: el resaltado conserva el beige de la leyenda |
| D1 Énfasis luminoso invertido en abstención | Rampa **tipo magma** (oscuro→amarillo brillante): lo que brilla es la abstención ALTA (el dato de legitimidad); etiqueta ">65% · abstención crítica" |
| D2 Media nacional sin anclar | Etiqueta de clase "35–45% · incluye la media nacional (42%)" |
| E1 Sobreploteo de puestos | Opacidad .55→**.4**, sin outline, radios menores, **blendMode "screen"**: la acumulación comunica densidad (las ciudades brillan) |
| A6/4.6 parcial | Indicador **"Dibujando el mapa…"** mientras `layerView.updating` (coroplético y puestos) |

**Aciertos confirmados por el auditor (sin cambio):** esquemas correctos por modo, breaks simétricos,
beige de empate, blanco neutro en puestos, etiquetas de ciudades.

**Diferidos:** E2 escalado perceptual declarado (Flannery), B1-futuro vista ponderada por población
(cartograma), A6 completo (teselas vectoriales/feature reduction), A5 verificación "sin datos" (hoy
0 municipios fuera de clase — n/a).

**⚠️ Requiere regenerar:** `python -m src.despliegue.web_data` (crea `departamentos_2026.geojson`;
sin él la capa de límites 404ea) + `npm run build`.

---

## Adenda · Arquitectura de datos: todo desde Cloudflare R2 (ParquetLayer)

El visor **no sirve datos desde Vercel**: todo se carga desde object storage (Cloudflare R2). El
deploy solo lleva HTML/JS/CSS + los workers del SDK.

| Capa / dato | Carga |
|---|---|
| **Municipios** | **`ParquetLayer`** (SDK 5.0 beta) lee `pronostico_web.parquet` de R2 → render con `FeatureLayer` cliente |
| Puestos · Departamentos | `GeoJSONLayer` desde R2 |
| `matrices.json` · `resumen.json` | `fetch` desde R2 |

**ParquetLayer beta revivido con R2 (validado).** El README del proyecto previo
(`../ELECCIONES2026PrimeraV`) daba el beta por roto (su worker WASM pide un byte-range `end==filesize`
off-by-one que el dev server de Vite clampea mal → aborta). Se **validó por HTTP** que R2 lo tolera
(206 clampado), con CORS abierto (`*`, expone `Content-Range`) y preflight 204. **Confirmado en
navegador:** `[municipios] GeoParquet (R2) vía ParquetLayer · 1121 features`.

**Requisitos del patrón** (`config.ts`, `capa.ts`, `scripts/copy-assets.mjs`):
- `esriConfig.assetsPath = "/assets"` + copia de `@arcgis/core/assets` a `public/assets` (~43 MB,
  gitignored) en `predev`/`prebuild` — el worker WASM debe ser **same-origin** o aborta el range.
- `pronostico_web.parquet` = GeoParquet **display-ready** (banda `pred_lo/pred_hi` + sin exterior +
  geometría DANE), emitido por `web_data.py`.
- `web_data.py` también **lee sus insumos desde R2** (sin fallback local; caché en `data/_remoto/`).
- Escotilla `USAR_PARQUET=false` → `GeoJSONLayer` desde R2 (sin beta), por si el SDK regresa.

**Subir a R2** tras regenerar (`/predicciones/`): `pronostico_web.parquet`, `departamentos_2026.geojson`,
`puestos_2026.geojson`, `matrices.json`, `resumen.json`. CORS del bucket ya abierto.

**Open Graph:** meta `og:*`/`twitter:card` en ambas páginas + imagen `og.svg` (rasterizar a `og.png`
1200×630 y confirmar el dominio de deploy en los meta).
