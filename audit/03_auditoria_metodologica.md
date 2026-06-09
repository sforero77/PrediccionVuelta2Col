# 03 · Auditoría metodológica

> **Objetivo:** verificar que la cadena **dato crudo → modelo → mapa** respeta el protocolo
> declarado (CRISP-DM con compuertas, dos capas, dos motores), que es **reproducible**, y que
> el visor no rompe ninguna decisión cerrada (D1–D4, ADRs) ni cae en las trampas conocidas.

**Fuentes de verdad:** `AGENT.md`, `docs/anexo_A_fundamento_metodologico.md`,
`docs/anexo_B_suite_validacion.md`, `docs/decisiones/ADR-*`, `reportes/auditoria_metodologica.md`.

> **Estado:** ✅ revisado. **1 🔴 · 2 🟠 · 3 🟡.** La arquitectura se respeta en lo grande
> (municipio como unidad, puestos como display), pero el visor **usa un framing PROHIBIDO**
> (abstención "competidor"), **filtra un consulado** y **no cierra una compuerta de Fase 7**.

---

## A. Respeto a la arquitectura de dos capas

- [~] El visor no llama "inferencia ecológica" al pronóstico 2026 en el cuerpo, **pero el subtítulo de `index.html:67` ("…inferencia ecológica sobre balotajes históricos") es ambiguo** y puede leerse como el método de 2026 (que es matriz asumida × R1, no EI) (ver H2).
- [x] La EI se atribuye a la calibración sobre balotajes históricos (`historia.html:113` "Promediando los balotajes análogos (2018, 2022)").
- [~] El scrollytelling distingue calibración de transporte de forma **implícita** (pasos 04 vs 07), pero **no dice explícitamente que la matriz se *asume* para 2026** ni que ahí está el riesgo n=1.
- [x] No se afirma que la transferencia 2026 fue observada/medida ("Nadie lo observa directamente — el voto es secreto", `historia.html:77`).

## B. Dos motores y el backtest

- [~] El visor presenta el resultado del motor que el backtest seleccionó (empate → parsimonioso), **pero no es verificable desde el dato servido** cuál motor generó `pred_esp_r2` (EI-transporte vs parsimonioso producen ~52% ambos) (ver H4).
- [x] No se presenta el EI-transporte como superior (`historia.html:129`, `index.html:93`).
- [x] El mensaje "la sofisticación no supera al modelo simple" está presente y enmarcado como resultado válido.

## C. Decisiones cerradas (NO reabrir) — ADRs y D1–D4

- [x] **ADR-001:** la unidad de popups/estimación es **municipio**; no se presenta H3 ni puesto como unidad de pronóstico. (Nota: ADR-001 figura como "🟡 PROPUESTA — pendiente de confirmación", no ACEPTADA aún — `ADR-001:Estado`.)
- [x] La capa "Puestos de votación" se rotula "**el dato crudo recolectado**" (`main.ts:21`), no como predicción a nivel puesto — respeta "puesto fuera de ruta crítica".
- [x] **D1:** español-first, abierto, reproducible — reflejado en la UI.
- [x] **D2/D3:** publicación pre-21-jun con la banda gestionando el riesgo reputacional.
- [ ] **Elemento PROHIBIDO en la UI:** `main.ts:19` trata la abstención como **"el tercer competidor"**, exactamente lo vetado por `AGENT.md:28` y `anexo_A:59` ("turnout, no competidor") (ver H1).

## D. Reproducibilidad de los datos del visor

- [x] `web/README.md` documenta la regeneración (`salida/despliegue/pronostico_2026.parquet` → `python -m src.despliegue.geoparquet` + export); pasos plausibles (no ejecutados en esta auditoría).
- [ ] **Datos hardcodeados en el front desincronizados del reporte:** la banda [37,67] del HTML/`README.md` no coincide con `fase5_6:32` [37.4–63.4] (ver H3 / eje 02-H3).
- [~] La geometría simplificada (~300 m) se declara en `web/README.md`; no verifiqué que no altere la asignación municipio↔valor (requiere el parquet de origen).
- [~] Semilla/determinismo: `limites_publicos.md:49` afirma "semilla fija"; no reproducible en esta auditoría (sin entorno Python del pipeline).
- [x] `dist/data/*` es **idéntico** a `public/data/*` (md5 iguales en los 3 archivos) — el build sirve los mismos datos.

## E. Convenciones de datos (obligatorias del proyecto)

- [x] Códigos territoriales **string con ceros a la izquierda** (`cod_mpio`, `dane`) preservados en el GeoJSON.
- [x] CRS **EPSG:4326** (lon/lat verificados en rango Colombia: lon −77..−67, lat ~−4..13).
- [x] **Coma decimal** convertida a float: `pred_esp_r2` etc. son números, no strings "52,3".
- [~] Agrupación "Others (<~3%)": el popup **omite** una categoría "Otros" en 1ª vuelta (solo 4 candidatos), aceptable; no la duplica.
- [x] Renormalización a válidos: `pred_esp_r2 + pred_cep_r2 = 100` exacto → ganador sobre válidos.

## F. Trampas conocidas (no repetir)

- [~] **Snapshot `mdhm`:** los R1 del visor deberían ser del preconteo final; no verificable desde el front (los reportes declaran "snapshot ACT ≈ final").
- [x] **Conflicto PROJ:** el GeoJSON no muestra geometría corrupta (rangos lon/lat válidos).
- [ ] **Consulados/exterior (`88xxx`):** **falla** — `88540 LUXEMBURGO / CONSULADOS` aparece como feature fantasma (datos null) en vez de excluirse (ver H1 / eje 02-H1).
- [~] **Crosswalk 2018↔2026:** las 1.184 features válidas tienen valor sin huecos aparentes; no comparé el universo de municipios 2026 oficial.

## G. Trazabilidad y QA (suite del Anexo B)

- [~] Compuertas 1–5: `reportes/validacion_compuertas.md` y `auditoria_metodologica.md` documentan reconciliación 10/10 (dif=0) y certificación 2–3%; no reauditadas aquí celda por celda.
- [ ] **No existe un reporte de Fase 7 (visualización)** que cierre su propia compuerta; los hallazgos de estos audit deberían materializarse en uno (ver H5).
- [x] Decisiones visibles ancladas a ADR/bibliografía (clusters, unidad municipio, prohibiciones).
- [~] La auditoría de sesgos (`conciencia_metodologica.md`) está parcialmente reflejada: el visor omite los límites "outsider" y "cisne 2014" (eje 01-H7).

## H. Integridad de la cadena en producción

- [x] `npm run build` → `dist/` sirve los **mismos** datos que `public/data/` (verificado por md5).
- [x] El `dist/` versionado corresponde a la corrida actual de `public/data/` (idénticos).
- [~] No comparé el parquet de origen contra el GeoJSON publicado (sin entorno del pipeline); la cadena interna del GeoJSON es consistente (suma=100, banda contiene punto).

---

## Hallazgos

| # | Sev | Ubicación (archivo/reporte) | Hallazgo | Recomendación |
|---|-----|------------------------------|----------|---------------|
| 1 | 🔴 | `main.ts:19` + `pronostico_2026.geojson` idx 1160 | Doble violación metodológica: (a) la UI trata la abstención como **"tercer competidor"** — PROHIBIDO por `AGENT.md:28`/`anexo_A:59`; (b) un **consulado `88540`** se cuela como feature (datos null), justo la trampa "consulados/exterior" que el protocolo manda excluir. | (a) Reescribir el copy de abstención a "participación/legitimidad (descriptivo)". (b) Filtrar `88xxx`/exterior en el export del GeoJSON. |
| 2 | 🟠 | `index.html:67` | El subtítulo "inferencia ecológica sobre balotajes históricos" puede leerse como el método del pronóstico 2026, contradiciendo la arquitectura (2026 = matriz asumida × R1 observado, no EI). | Reformular: "matriz de transferencia histórica aplicada a la 1ª vuelta de 2026". Reservar "inferencia ecológica" para la calibración. |
| 3 | 🟠 | `index.html:76`, `web/README.md`, `historia.html:158` | Dato hardcodeado en el front **desincronizado del reporte de pronóstico**: banda [37,67] vs `fase5_6:32` IC95% [37.4–63.4]. Rompe la regla "la banda proviene de reportes, no hardcodeada". | Single source of truth: derivar la banda del parquet/CV y regenerar UI + docs juntos. |
| 4 | 🟡 | `pronostico_2026.geojson` (`pred_esp_r2`) | No es verificable desde el dato servido si `pred_esp_r2` es el **parsimonioso desplegado** o el EI-transporte (el backtest manda parsimonioso). Falta trazabilidad columna→motor. | Añadir metadato/columna `motor` o documentar en `web/README.md` que `pred_esp_r2` = salida del parsimonioso (motor desplegado). |
| 5 | 🟡 | `reportes/` (ausencia) | **No hay reporte de Fase 7 (visualización)** que cierre su compuerta, requerido por el protocolo de compuertas del Anexo B. | Crear `reportes/fase7_visualizacion.md` consolidando estos audit y marcando la compuerta. |
| 6 | 🟡 | `docs/decisiones/ADR-001` | ADR-001 (unidad = municipio), base de toda la cadena, sigue en estado **"PROPUESTA — pendiente de confirmación"**, no ACEPTADA, pese a estar ya implementada en producción. | Cerrar formalmente el ADR-001 antes de publicar (coherencia entre "decisión cerrada" y su estado). |

**Resumen del eje:** la metodología se respeta en lo estructural (municipio como unidad, puestos como display, suma a válidos, EI solo en calibración), pero el visor **reintroduce un framing explícitamente prohibido** y **filtra un consulado**, además de servir una banda no trazable y carecer de reporte de Fase 7. H1 bloquea.
