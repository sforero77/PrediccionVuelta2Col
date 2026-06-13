import esriConfig from "@arcgis/core/config.js";

// ParquetLayer (beta, SDK 5.0) carga un worker WASM. Si el SDK se sirve cross-origin desde
// js.arcgis.com, ese worker aborta el fetch por rangos del .parquet. Por eso servimos los assets
// del SDK SAME-ORIGIN desde /assets (los copia scripts/copy-assets.mjs en prebuild/predev).
esriConfig.assetsPath = "/assets";

// Datos en Cloudflare R2 (object storage con range requests + CORS abierto — validado: el
// off-by-one end==filesize devuelve 206 clampado, que es lo que el lector WASM necesita).
// Nada de datos pesados en Vercel: el deploy solo lleva HTML/JS/CSS.
const R2 = "https://pub-8ae944c7d4b944a0a5c3e5ef2ecae877.r2.dev/predicciones";

export const DATA = {
  municipios: `${R2}/pronostico_web.parquet`,         // ParquetLayer (GeoParquet display-ready)
  departamentos: `${R2}/departamentos_2026.geojson`,  // GeoJSONLayer
  puestos: `${R2}/puestos_2026.geojson`,              // GeoJSONLayer
  matrices: `${R2}/matrices.json`,
  resumen: `${R2}/resumen.json`,
} as const;

// Interruptor: ParquetLayer (true) vs GeoJSONLayer desde R2 (false). AR5: el "plan B" es TEÓRICO
// hoy — pronostico_2026.geojson NO está subido a R2 (devuelve 404), así que poner false no
// rescataría el sitio sin subir ese archivo primero. Para activarlo de verdad: subir
// pronostico_2026.geojson a R2 y verificarlo, luego poner false.
export const USAR_PARQUET = true;
