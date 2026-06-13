# Regenerar artefactos y subir a R2 (tras la auditoría Fase 7)

El sitio en vivo lee **todo desde Cloudflare R2** (`web/src/config.ts`). Los cambios de **código del
front** (HTML/JS/CSS) entran solos con `git push` (Vercel reconstruye). Los cambios de **cifras/datos**
NO entran hasta re-subir los artefactos a R2. Esta guía cubre lo segundo.

> Los pipelines de `web_data.py` LEEN sus insumos desde R2 (`fuente()`), así que hay que subir los
> parquet intermedios a R2 **antes** de correr `web_data`. De ahí el orden de abajo.

---

## Track A — Banda t(3) [29–72] (headline) · 1 archivo, bajo riesgo

La banda nacional ya está regenerada localmente. Para que el veredicto en vivo muestre `[29–72]` y
`≈50/50`:

1. **Subir a R2:** `web/public/data/resumen.json`  ← ya regenerado por el pipeline (t-Student gl=3).
2. (Consistencia, opcional pero recomendado) subir también el cv parquet para que re-correr
   `web_data` reproduzca el mismo `resumen.json`:
   ```
   python -m src.transporte.transporte_relativo      # regenera data/interim/transporte/pronostico_2026_cv.parquet
   ```
   subir ese `pronostico_2026_cv.parquet` a `R2/predicciones/`.

Con esto + `git push` (deploy del front), el veredicto público queda en t(3). **Verificar:**
`curl https://pub-….r2.dev/predicciones/resumen.json` → `{"lo":29.3,"hi":72.1,...}`.

---

## Track B — Datos del MAPA (DANE D1 + bandas municipales E3/E4) · revisar antes de subir

Cambia el choropleth/popups. **Revisar el mapa local antes de subir** (estas cifras municipales
cambian de ancho y, en el caso del DANE, de identificador). Orden:

```
python -m src.despliegue.geoparquet        # D1: DANE oficial San Andrés 88001 / Providencia 88564
python -m src.transporte.montecarlo        # E4: bandas municipales sin doble conteo de spread
```
2. Subir a `R2/predicciones/`: `pronostico_2026.parquet`, `montecarlo_muni_2026.parquet`.
3. Regenerar los artefactos display-ready (lee de R2):
```
python -m src.despliegue.web_data          # → web/public/data/{pronostico_web.parquet, *.geojson, *.json}
```
4. Subir a `R2/predicciones/`: `pronostico_web.parquet` (lo que lee el ParquetLayer del mapa).
5. Revisar `npm run dev` en `web/` y comparar el mapa contra el anterior antes de dar por bueno.

> **Pendiente de decisión (E3/M1):** el choropleth (`pred_esp_r2`) usa el motor de **clusters** y el
> veredicto usa el **parsimonioso** — difieren hasta ~12pp por municipio, lo que puede voltear la
> etiqueta de competitividad del popup. Track B NO reconcilia los motores (solo corrige DANE y el
> doble conteo del MC). Alinear ambos a un solo motor es un cambio mayor que conviene ver con calma.

---

## Track C — Compresión (R2 hallazgo, opcional)

`puestos_2026.geojson` (2.29 MB) se sirve sin comprimir. Subir una versión `gzip` con metadata
`Content-Encoding: gzip` (−88%) reduce mucho la transferencia de la vista "Puestos".

---

## Acciones que NO puedo hacer yo (humano)

- **Subir los archivos a R2** (no tengo credenciales de tu bucket).
- **Hacer público el repo** `github.com/sforero77/PrediccionVuelta2Col` (hallazgo T1, da 404).
- **Rasterizar `og.png`** desde `web/public/og.svg` (1200×630) y commitearlo (hallazgo S1).
- **Probar en un móvil real** (la gaveta V1/V2/V3 y el rendimiento de puestos TU7).
