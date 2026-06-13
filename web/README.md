# Web — Pronóstico balotaje 2026 (Fase 7)

Visor de presentación con **ArcGIS Maps SDK for JavaScript 5.0** (vanilla TS + Vite) del
pronóstico territorial de la segunda vuelta presidencial 2026, para **GeoAI LATAM**.

## Correr

```bash
cd web
npm install
npm run dev      # http://localhost:5173
```

Build de producción: `npm run build` → `dist/`.

## Qué muestra
Un mapa de Colombia (municipios) con 3 capas conmutables y el veredicto honesto en el panel:
1. **¿Quién gana?** — cuota predicha de De la Espriella (coroplético **divergente en 50%**).
2. **Geografía política** — clusters data-driven por perfil de 1ª vuelta (bastiones Cepeda/Espriella).
3. **Abstención** — legitimidad (salida descriptiva separada).

Popups por municipio (1ª vuelta, pronóstico 2ª, cluster, abstención) y leyenda dinámica.

## Datos
`public/data/pronostico_2026.geojson` (**1.121 municipios** colombianos) — generado desde
`salida/despliegue/pronostico_2026.parquet` (geometría DANE completa, sin simplificar).
Regenerar: `python -m src.despliegue.web_data` (excluye exterior/`CONSULADOS` y placeholders).

**Fuente de los parquets:** `web_data.py` baja los 4 parquets desde **Cloudflare R2**
(`…r2.dev/predicciones/…`, con User-Agent de navegador) y cae a la copia **local** si R2 falla —
así el visor se regenera sin el árbol de datos local. La caché va a `data/_remoto/` (gitignored).
Las **matrices** (`matrices.json`) siguen leyéndose de los CSV locales `data/interim/geografico/`
(no están en R2); para un regen 100% portable habría que subir esos CSV también.

## Trazabilidad de cifras (single source of truth)
Todas las cifras de cara al público salen del reporte de pronóstico desplegado
(`../reportes/fase5_6_pronostico.md`):

- **Motor desplegado:** `pred_esp_r2` es la salida del motor **parsimonioso** (el backtest da
  empate en MAE 0.063 vs 0.066 → desempate a favor del simple). NO es inferencia ecológica: el
  pronóstico 2026 es matriz de transferencia histórica × 1ª vuelta observada.
- **Número nacional:** mediana **50.2%** (transporte calibrado por CV, corregido −1.8pp por sesgo
  out-of-sample), banda 95% **[37%, 63%]**, **P(victoria) 51%/49%**. El promedio simple de
  municipios (~56%) NO se usa como cifra nacional (sobrerrepresenta lo rural pro-Espriella).
- **Exterior excluido:** los 64 consulados (`dep="CONSULADOS"`, cod `88xxx`) y placeholders sin
  código se filtran del choropleth y de los agregados (no son municipios colombianos).
- **1ª vuelta (copy de la historia):** 43.7 / 40.9 / 6.9 / 4.3 son los oficiales nacionales
  (Registraduría); difieren ~0.8pp del agregado del GeoJSON por la base de ponderación. Ambas
  correctas; el copy usa el oficial nacional.

## Notas técnicas (SDK 5.0)
- **Basemap oscuro keyless:** `dark-gray-vector` (ID legacy, se sirve sin API key). Con
  `VITE_ARCGIS_API_KEY` se puede usar `arcgis/dark-gray`.
- **GeoJSONLayer** (no ParquetLayer) → carga local desde el dev server sin object storage.
- Map Components (`arcgis-map`, `arcgis-legend`) + Core API para capas/renderers.
- Tema editorial oscuro; el color vive en los mapas, no en la UI.

> El número nacional es un **punto con banda [37%, 67%]** — el mapa muestra el patrón, no una certeza.
> Ver `../docs/limites_publicos.md`.
