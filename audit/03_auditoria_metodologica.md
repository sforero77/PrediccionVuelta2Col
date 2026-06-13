# 03 · Auditoría metodológica · Ronda 2 (post-fix)

> **Objetivo:** verificar que la cadena **parquet → export → mapa** respeta el protocolo (CRISP-DM
> con compuertas, dos capas, dos motores), que es **reproducible desde el parquet de origen**, y
> que el visor no rompe decisiones cerradas (D1–D4, ADRs) ni cae en las trampas conocidas.

**Fuentes de verdad:** `AGENT.md`, `docs/anexo_A_fundamento_metodologico.md`, `docs/anexo_B_suite_validacion.md`,
`docs/decisiones/ADR-*`, `reportes/`. **Origen del dato:** `salida/despliegue/pronostico_2026.parquet`.

> **Principio de esta ronda:** el parquet es la fuente única. El GeoJSON y toda cifra del front
> deben regenerarse con `python -m src.despliegue.web_data`. Marcar cualquier dato que viva solo
> en el front y no se derive del parquet.

> **Estado R2:** ✅ revisado. **1 🔴 · 0 🟠 · 2 🟡.** La arquitectura y la trazabilidad mejoraron
> mucho (subtítulo corregido, `web_data.py`, `fase7_visualizacion.md` cierra la compuerta). El
> único bloqueante es la **integridad del artefacto en disco** (bytes nulos, espejo de 02-H1).

---

## A. Respeto a la arquitectura de dos capas

- [x] El subtítulo describe 2026 como **"matriz de transferencia histórica aplicada a la 1ª vuelta de 2026"** (`index.html:82`) — ya no "inferencia ecológica".
- [x] La EI se atribuye a la **calibración** (2018, 2022) en `historia.html:119-120` y `web/README.md:34`.
- [x] El paso 04 distingue calibración (n=2) de incertidumbre/transporte (n=4) explícitamente (`historia.html:120-122`).
- [x] No se afirma que la transferencia 2026 fue observada ("el voto es secreto").

## B. Dos motores y el backtest

- [x] El visor presenta el resultado reconciliado al pronóstico desplegado (mediana 50.2, corrección de sesgo).
- [~] `pred_esp_r2` **no trae metadato de motor**; el reporte dice parsimonioso pero el dato no lo etiqueta (ver H2).
- [x] "La sofisticación no supera al modelo simple" presente (MAE 0.063 vs 0.066, `historia.html:137`).

## C. Decisiones cerradas (ADRs y D1–D4)

- [x] **ADR-001:** unidad = municipio; H3/puesto solo display.
- [x] La capa "Puestos" se rotula "el dato crudo recolectado" (`main.ts:24`).
- [x] **D1:** español-first, abierto, reproducible (reforzado con `setLocale("es")`).
- [x] **D2/D3:** publicación pre-21-jun con la banda gestionando el riesgo.
- [x] **Nada PROHIBIDO:** la abstención ya **no** se trata como "competidor" (`main.ts:22` reescrito) — verificado contra `AGENT.md:28`.

## D. Reproducibilidad desde el parquet (clave de esta ronda)

- [x] Existe `src/despliegue/web_data.py` (creado 2026-06-09) y `web/README.md` documenta la regeneración.
- [x] El filtro de exterior/`CONSULADOS` vive en `web_data.py` (per `fase7_visualizacion.md`); resultado verificado: 0 `CONSULADOS` en el GeoJSON.
- [x] Cifras nacionales (50.2 / [37,63] / P=51) **derivadas del reporte** `fase5_6` y propagadas como single source of truth.
- [~] Determinismo de dos regeneraciones: **no reverificado** (sin entorno Python del pipeline).
- [~] Geometría ~300 m no altera la asignación: declarado, no reverificado.
- [ ] **`dist/data` == `public/data` (md5 iguales) ✓ — pero AMBOS están corruptos** (relleno de bytes nulos); la igualdad md5 enmascara el defecto (ver H1).

## E. Convenciones de datos (obligatorias)

- [x] Códigos territoriales string con ceros a la izquierda preservados.
- [x] CRS **EPSG:4326** (extent en vivo: lon −79.5..−66.8, lat −4.2..12.5 ✓).
- [x] Coma decimal → float (sin strings "52,3").
- [~] El popup omite "Otros" en 1ª vuelta (solo 4 candidatos); aceptable, no los duplica.
- [x] Renormalización a válidos: `pred_esp_r2 + pred_cep_r2 = 100` exacto.

## F. Trampas conocidas (no repetir)

- [~] **Snapshot `mdhm`:** no verificable desde el front (reportes declaran "ACT ≈ final").
- [x] **Conflicto PROJ:** geometría con rangos lon/lat válidos, sin corrupción.
- [x] **Consulados/exterior (`88xxx`):** **excluidos** — 0 `CONSULADOS` / 0 `88xxx` en el GeoJSON (corregido respecto a R1).
- [~] **Crosswalk 2018↔2026:** 1.121 features con valor, sin huecos aparentes; universo no contrastado contra la lista oficial DANE.
- [~] **San Andrés / Providencia siguen presentes** (`cod 56001/56004`), **pero con `dane=null`** (no con 88001/88564) — presentes sí, pero sin DANE (ver 02-H2).

## G. Trazabilidad y QA (Anexo B)

- [~] Compuertas 1–5: documentadas en `validacion_compuertas.md`/`auditoria_metodologica.md`; no reauditadas celda a celda.
- [x] El visor no introduce afirmaciones sin respaldo (cifras ancladas a `fase5_6`).
- [x] Decisiones visibles ancladas a ADR/bibliografía.
- [x] La auditoría de sesgos se refleja: el visor ahora incluye outsider y 2014.
- [x] **`reportes/fase7_visualizacion.md` existe y marca la compuerta de Fase 7 como ✅ PASA** — corregido (era el hueco 03-H5 de R1).

## H. Integridad de la cadena en producción

- [~] El build `dist/` sirve los mismos bytes que `public/` (md5 iguales) — **incluyendo el relleno corrupto** (ver H1).
- [~] Divergencia parquet ↔ GeoJSON: muestra interna consistente (suma=100, banda contiene punto); no contrastado contra el parquet directamente.
- [~] `npx tsc --noEmit` limpio: **afirmado en `fase7_visualizacion.md`**, no reejecutado en esta auditoría.

---

## Hallazgos

| # | Sev | Ubicación (archivo/reporte) | Hallazgo | Recomendación |
|---|-----|------------------------------|----------|---------------|
| 1 | 🔴 | `web/public/data/*.geojson`, `web/dist/data/*` (espejo de 02-H1) | La regeneración (`web_data.py` / post-proceso) dejó el GeoJSON con **429.469 bytes nulos** de relleno en disco, en public **y** dist. La cadena de producción (`dist/` → host estático) serviría el archivo corrupto → `JSON.parse` falla → mapa roto. Vite (dev) lo enmascara. La compuerta de Fase 7 marca "dist==public ✓" pero **no comprueba integridad del archivo**. | Escribir el GeoJSON con truncado (no `r+`); regenerar; añadir a la compuerta un check `tamaño_archivo == longitud_JSON` y un `JSON.parse` de humo sobre el `dist/` final. |
| 2 | 🟡 | `pronostico_2026.geojson` (sin columna `motor`) | No es trazable desde el dato cuál motor (parsimonioso vs EI-transporte) generó `pred_esp_r2`; el reporte lo dice, el archivo no. | Añadir `motor` o una nota en `web/README.md`/cabecera del GeoJSON. |
| 3 | 🟡 | `docs/decisiones/ADR-001` | ADR-001 (unidad = municipio), base de toda la cadena, sigue en estado **"PROPUESTA — pendiente de confirmación"** pese a estar implementado en producción. | Cerrar formalmente el ADR-001 (y el ADR-002) antes de publicar. |

**Resumen del eje:** la metodología quedó **bien cerrada**: arquitectura correcta, exterior excluido, framing prohibido eliminado, y por primera vez existe el reporte de Fase 7 que cierra la compuerta. El único bloqueante es **operacional** (artefacto de datos corrupto en disco, H1), no de método.
