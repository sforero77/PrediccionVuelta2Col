# AGENT.md — contexto operativo del proyecto

Pronóstico del balotaje presidencial Colombia 2026 (CRISP-DM con compuertas).
Contexto completo en `docs/`. **No avanzar de fase sin pasar su compuerta.**

- `docs/fase1_comprension_del_negocio.md` — negocio, criterios de éxito, decisiones D1–D4.
- `docs/anexo_A_fundamento_metodologico.md` — método, stack, bibliografía.
- `docs/anexo_B_suite_validacion.md` — QA por fase (compuertas).
- `docs/decisiones/` — ADRs (decisiones de arquitectura).

## Decisiones cerradas (NO reabrir)
- **D1** Público (GeoAI LATAM): repo abierto, español-first, reproducible.
- **D2** Publicar **antes del 21-jun**: el tiempo es la restricción dominante.
- **D3** Éxito dual: rigor reproducible + acierto (riesgo reputacional asumido).
- **D4** Histórico: ruta crítica **2018+2022**; 2010/2014 solo si pasan la compuerta a tiempo.
- **ADR-001** Unidad de estimación = **municipio**; H3 = solo display; puesto fuera de ruta crítica.

## Dos capas (la distinción central)
- **Calibración** (terreno sólido): EI estima matrices R1→R2 donde se observan **ambas rondas** (2018, 2022). SOLO aquí corre inferencia ecológica.
- **Transporte** (riesgo aislado): matriz histórica → 2026 vía `lp_apriori`. El pronóstico 2026 es **matriz asumida × R1 observado**, NO inferencia ecológica.

## Dos motores (el backtest decide)
Parsimonioso (cuotas R1→R2, co-primario) vs. EI-transporte (`nslphom` + transporte).
Backtest: calibrar 2018 → predecir R2 2022. Menor MAE se despliega; **empate → parsimonioso**.

## PROHIBIDO (descartado con respaldo)
Deep learning · series temporales · OLS independiente por candidato · covariables-moduladoras
y **nivel mesa/puesto en la ruta crítica** · tratar abstención como "competidor".

## Convenciones de datos (obligatorias)
- Códigos territoriales **string con ceros a la izquierda** (nunca int).
- **Coma decimal** colombiana → float sin pérdida.
- CRS **EPSG:4326** en disco; **EPSG:9377** para área.
- Esquema estrella con dimensión `eleccion` (`año`, `ronda`, `nivel`) parametrizada.
- Agrupación **"Others"** (<~3%) con mismo umbral en todas las elecciones.
- Renormalizar a **votos válidos** (50%+1) antes de declarar ganador.

## Trampas conocidas (no repetir)
- **Snapshot `mdhm`:** el endpoint ACT puede servir ceros (T-0). Validar que es el preconteo final.
- **Conflicto PROJ en Windows:** limpiar PROJ_LIB/PROJ_DATA antes de importar geopandas; escribir tablas no espaciales primero, geometría al final.
- **Consulados/exterior (`88xxx`):** `right_only` en el join; manejar explícito.
- **Municipios nuevos / cambios de límite** 2018↔2026 → crosswalk validado contra conteos oficiales antes de cualquier join histórico.

## Entorno
Orquestación Python (env conda; ver `environment.yml`). Núcleo EI en **R**
(`lphom`/`ecolRxC`/`eiPack`). Puente `rpy2` vs PyEI: decisión de Fase 4.
Mientras tanto, env de trabajo: conda **`geocopilot`** (tiene pyarrow+geopandas+pysal).
Ejecutar con el intérprete del env directamente (Windows: NO `conda run`).

## Estilo de trabajo
- Español en docs/comentarios de cara al repo; código/variables en inglés está bien.
- Scripts idempotentes, parametrizados, semilla fija, sin rutas hardcodeadas.
- Cada fase produce su reporte `.md` en `reportes/` con el checklist de compuerta.
- **Ante cualquier discrepancia de datos: detenerse y reportar**, no imputar en silencio.
- No optimizar prematuramente; el plazo manda. Ruta crítica: 2018+2022.

## Web / Fase 7 (visor `web/`)
- Vanilla TS + Vite + ArcGIS Maps SDK 5.0. Detalle en `web/README.md` y `reportes/fase7_visualizacion.md`.
- **Datos 100% desde Cloudflare R2** (`…r2.dev/predicciones/`), nada en el host. Municipios vía
  **`ParquetLayer`** (beta, validado con R2) → `FeatureLayer`; puestos/deptos vía `GeoJSONLayer`-R2;
  `matrices.json`/`resumen.json` vía `fetch`-R2. URLs en `web/src/config.ts` (`DATA`).
- Requiere assets del SDK same-origin (`esriConfig.assetsPath="/assets"` + `scripts/copy-assets.mjs`).
- `python -m src.despliegue.web_data` lee insumos **desde R2** y emite `pronostico_web.parquet`
  (display-ready: banda + sin exterior + DANE) + geojson/json → **subir a R2 tras regenerar**.
- Cifras de cara al público trazables a `reportes/fase5_6`: 50.2% / banda t-Student(3) [29,72] / P≈50/50 (51 vs 49, volado n=4; ver `docs/decisiones/ADR-003`).

## Insumos heredados (proyecto previo, `../ELECCIONES2026PrimeraV`)
- Ingest Registraduría 2026 R1 + esquema estrella (`salida/modelo/*.parquet`).
- Geometría DANE MGN 2024 (`salida/raw/mgn/`).
- Clasificación ideológica editorial `BLOQUE_V1` (insumo de bloques).
- **Patrón ParquetLayer-desde-R2** (`web/src/layers/analisis.ts` allá) — reusado en Fase 7.
