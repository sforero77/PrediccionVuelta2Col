// Copia los assets del SDK de ArcGIS (workers + WASM) a public/assets para servirlos SAME-ORIGIN.
// Requisito de ParquetLayer (beta): su worker WASM cross-origin aborta el fetch por rangos.
// ~43 MB, gitignored. Corre en prebuild/predev.
import { cpSync, existsSync } from "node:fs";

const src = "node_modules/@arcgis/core/assets";
const dst = "public/assets";

if (!existsSync(src)) {
  console.error(`[copy-assets] No existe ${src} — ¿corriste 'npm install'?`);
  process.exit(1);
}
cpSync(src, dst, { recursive: true });
console.log(`[copy-assets] ${src} -> ${dst}`);
