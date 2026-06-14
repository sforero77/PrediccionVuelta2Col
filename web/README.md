# Web — Pronóstico balotaje 2026 (Fase 7)

Visor de presentación con **ArcGIS Maps SDK for JavaScript 5.0** (vanilla TS + Vite) del
pronóstico territorial de la segunda vuelta presidencial 2026, para **GeoAI LATAM**.

**Todos los datos se sirven desde Cloudflare R2** (object storage). El deploy (Vercel) solo lleva
HTML/JS/CSS + los workers del SDK — **cero datos del proyecto en el host**.

## Correr

```bash
cd web
npm install            # postinstall no copia assets; lo hace predev/prebuild
npm run dev            # http://localhost:5174  (predev copia los assets del SDK a public/assets)
```

Build de producción: `npm run build` → `dist/` (prebuild copia los assets del SDK).

## Deploy (Vercel)

`vercel.json` fija framework=Vite, build=`npm run build`, output=`dist`. Al importar el repo en
Vercel: **Root Directory = `web`** (el app vive en el subdirectorio). El resto es automático —
`npm install` deja `@arcgis/core`, el `prebuild` copia los assets a `public/assets`, y Vite emite
`dist/` con `index.html` + `historia.html` + `assets/`. Los datos se sirven desde R2 (CORS abierto),
así que **el deploy no necesita ningún archivo de datos**.

Tras el primer deploy (cuando sepas la URL `*.vercel.app` o el dominio):
1. Reemplazar `geoai-latam.github.io/PrediccionVuelta2Col` por el dominio real en los meta
   `og:*`/`twitter:*` de `index.html` y `historia.html`.
2. Rasterizar `public/og.svg` → `public/og.png` (1200×630) para el preview al compartir
   (abrir el SVG en el navegador y capturar, o un conversor online).

## Qué muestra

Mapa de Colombia con **4 vistas conmutables** + veredicto honesto en el panel:

1. **¿Quién gana?** — cuota predicha de De la Espriella (coroplético **divergente en 50%**).
2. **Geografía política** — clusters data-driven por perfil de 1ª vuelta.
3. **Abstención** — participación/legitimidad (salida descriptiva separada).
4. **Puestos de votación** — 13.485 puntos estilo *firefly* (densidad = ciudades encendidas).

Popups por municipio (1ª vuelta + pronóstico 2ª con banda + cluster + abstención), leyenda dinámica
con nombres humanos, contornos departamentales, búsqueda por municipio. Más una **historia**
scrollytelling (`historia.html`).

## Arquitectura de datos (todo desde R2)

| Capa / dato | Cómo se carga |
|---|---|
| **Municipios** | **`ParquetLayer`** (SDK 5.0 beta) lee `pronostico_web.parquet` desde R2 → render con `FeatureLayer` cliente |
| Puestos | `GeoJSONLayer` ← `puestos_2026.geojson` (R2) |
| Departamentos | `GeoJSONLayer` ← `departamentos_2026.geojson` (R2) |
| Matrices (historia) | `fetch` ← `matrices.json` (R2) |
| Cifras nacionales | `fetch` ← `resumen.json` (R2) |

URLs centralizadas en `src/config.ts` (`DATA`). Base R2: `…r2.dev/predicciones/`.

**Por qué ParquetLayer + R2 (y por qué los assets same-origin):** el lector WASM de ParquetLayer
(beta) pide un byte-range con `end == filesize` (off-by-one). El dev server de Vite lo clampea mal y
el lector aborta; **R2 lo tolera** (devuelve 206 con los bytes disponibles — validado por HTTP, igual
que CORS abierto y preflight 204). Además el worker WASM, si se carga cross-origin desde
js.arcgis.com, aborta el fetch por rangos → por eso `esriConfig.assetsPath = "/assets"` y
`scripts/copy-assets.mjs` copia `node_modules/@arcgis/core/assets` → `public/assets` (~43 MB,
gitignored) en `predev`/`prebuild`. **Confirmado en navegador:** carga 1.121 features.

> **Escotilla:** si el beta fallara, `src/config.ts → USAR_PARQUET = false` cae a `GeoJSONLayer`
> desde R2 (subir `pronostico_2026.geojson` junto al parquet). Mismo resultado, sin beta.

## Regenerar los datos

```bash
python -m src.despliegue.web_data
```

Lee los parquets **desde R2** (sin fallback local; `data/_remoto/` es la caché, gitignored) y escribe
en `web/public/data/`: `pronostico_web.parquet` (municipios display-ready, con banda), los geojson de
puestos/departamentos, y `matrices.json`/`resumen.json`. **Tras regenerar, subir esos archivos a R2**
(`/predicciones/`) — el visor los consume desde ahí, no desde `public/data/`.

Insumos del pipeline (en R2 `/predicciones/`): `pronostico_2026.parquet`, `puestos_2026.parquet`,
`montecarlo_muni_2026.parquet`, `pronostico_2026_cv.parquet`. Las **matrices** se leen aún de CSV
locales (`data/interim/geografico/`); subirlos a R2 para un regen 100% portable.

## Trazabilidad de cifras (single source of truth)

Todas las cifras de cara al público salen del reporte de pronóstico desplegado
(`../reportes/fase5_6_pronostico.md`):

- **Un solo motor (coherente, auditoría M1/E3 resuelta):** el **choropleth por municipio**
  (`pred_esp_r2`, el conteo "lidera en N municipios" y las **bandas** del popup) y el **número nacional
  del veredicto** usan TODOS el motor **parsimonioso / transporte calibrado por CV**
  (`transporte_relativo.py`, vía `geoparquet.py` → `pred_share_R`). Antes el choropleth usaba el motor de
  clusters (~60% nacional) mientras el veredicto usaba el parsimonioso — se reconcilió al parsimonioso
  (cambio mínimo: ~5 municipios). Los **clusters** se conservan solo como capa descriptiva "Geografía
  política" (`cluster_label`), ya no producen el pronóstico. NO es inferencia ecológica (esa solo calibra
  2018/2022): el 2026 es matriz de transferencia histórica × 1ª vuelta observada.
- **Número nacional:** mediana **50.2%** (transporte calibrado por CV; el transporte sobre-estima a
  De la Espriella en +1.8pp out-of-sample, que se **resta** del punto 52.0%), banda 95% **[29%, 72%]**
  (**t-Student gl=3**, no Normal — honesta para n=4; ver `docs/decisiones/ADR-003`). **P(victoria) ≈50/50**
  (51 vs 49, indistinguible de un volado con n=4). El promedio simple de municipios (~56%) NO se usa.
  Vive en `resumen.json`, leído por el front con fallback.
- **Banda por municipio** (`pred_lo`/`pred_hi`): incertidumbre de **composición** (transferencia) del
  Monte Carlo, anclada al punto parsimonioso del choropleth (ya del mismo motor, E3 resuelto); más
  estrecha que la banda nacional por diseño (no incluye el error OOS).
- **Exterior excluido:** consulados (`dep="CONSULADOS"`, cod `88xxx`) y placeholders se filtran →
  1.121 municipios colombianos.

## Notas técnicas (SDK 5.0)

- **Basemap oscuro keyless:** `dark-gray-vector` (ID legacy, sin API key). Con `VITE_ARCGIS_API_KEY`
  se puede usar `arcgis/dark-gray`.
- **ParquetLayer (beta) → FeatureLayer** para municipios; assets del SDK servidos same-origin.
- Map Components (`arcgis-map`, `arcgis-legend`, `arcgis-search`) + Core API para capas/renderers.
- Geometría **DANE completa** (sin simplificar); puntos en estilo *firefly* vía efecto `bloom`.
- Tema editorial oscuro; el color vive en los mapas, no en la UI.

> El número nacional es un **punto (50.2%) con banda [37%, 63%]** — el mapa muestra el patrón, no una
> certeza. Ver `../docs/limites_publicos.md` y `../reportes/fase7_visualizacion.md`.
