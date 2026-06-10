# 02 · Auditoría estadística · Ronda 2 (post-fix)

> **Objetivo:** verificar que cada número, barra, banda y agregado que la UI muestra es correcto,
> bien calculado y honestamente comunicado, y que **deriva del parquet de origen** (no de valores
> hardcodeados en el front). Foco: confirmar los fixes y cazar regresiones.

**Superficie:** `web/src/main.ts`, `web/src/popup.ts`, `web/src/capa.ts`, `web/public/data/*`.
**Contraste:** `salida/despliegue/pronostico_2026.parquet` (fuente), `reportes/fase5_6_pronostico.md`.

> **Nota de origen:** la cadena correcta es **parquet → `python -m src.despliegue.web_data` → GeoJSON**.
> Toda cifra de cara al público debe poder regenerarse desde el parquet; marcar como hallazgo
> cualquier número que viva solo en el HTML/TS y no se derive del dato.

> **Estado R2:** ✅ verificado con Python sobre el GeoJSON servido **y en navegador**.
> **1 🔴 · 0 🟠 · 1 🟡 · 2 🔵.** Los fixes numéricos son correctos, pero la regeneración dejó
> **el GeoJSON corrupto en disco** (relleno de bytes nulos) — bloqueante para producción (H1).

---

## A. Integridad de los datos fuente (`public/data/`)

- [x] `pronostico_2026.geojson` tiene **1.121 municipios** — **0 exterior/`CONSULADOS`, 0 `empty`, 0 nulls** (verificado). Las ~65 entradas de exterior (ISRAEL, EE.UU.…) fueron eliminadas: eran las que inflaban el promedio simple.
- [x] Campos requeridos presentes en las 1.121 features.
- [x] `pred_esp_r2 + pred_cep_r2 = 100` exacto (desviación máx = 0.0).
- [x] `pred_lo ≤ pred_esp_r2 ≤ pred_hi` en el **100%** (0 violaciones).
- [~] Porcentajes en [0,100], sin NaN; **pero 2 features tienen `dane=null`** (San Andrés isla `cod 56001`, Providencia `cod 56004`) (ver H2). 32 bandas con `lo=0`, 40 con `hi=100` (degeneradas, ya anotadas en popup).
- [x] Códigos territoriales **string con ceros a la izquierda**; 0 duplicados de `cod_mpio`.
- [ ] **El archivo en disco está corrupto:** valido hasta el byte 1.693.686 y luego **429.469 bytes nulos (`\x00`)** de relleno, en `public/data` **y** `dist/data` (mismo md5). Parseo estricto falla; solo el dev server de Vite lo enmascara (ver H1).
- [x] `puestos_2026.geojson`: **13.485 puntos**, censo total **39.999.929 ≈ 40M** (sin cambios respecto a R1).

## B. Resumen nacional dinámico (`main.ts`)

- [x] Conteo `pred_esp_r2 > 50` correcto: **728 de 1.121** (verificado en datos y en vivo).
- [x] **Ya no se muestra el promedio simple** (~56%); el código lo comenta y lo descarta (`main.ts:51-52`).
- [x] La cifra nacional es **50.2%** (mediana del pronóstico desplegado), rastreable a `fase5_6:32`. (Nota: es la mediana de la *distribución del pronóstico*, distinta de la mediana entre municipios = 60.5% — bien etiquetada como "del pronóstico".)
- [x] Aparece el caveat **"ganar municipios ≠ ganar votos"** (`main.ts:55`).
- [x] El fallback `?? 52` fue **eliminado**; si la query falla → `catch` → "—" (`main.ts:58`).

## C. Banda de confianza e incertidumbre

- [x] Banda nacional **[37%, 63%]** coincide con `fase5_6_pronostico.md:32` ([37.4–63.4]) — corregida.
- [x] En el popup, la banda `lo–hi` se dibuja a escala 0–100; la línea del 50% en `left:50%` (`popup.ts:52-53`).
- [~] La banda por municipio se sirve en el GeoJSON; **no reverifiqué** que derive del CV/parquet (sin entorno Python del pipeline).
- [x] Bandas degeneradas (`lo=0`/`hi=100`) muestran "Banda al máximo: municipio pequeño, incertidumbre extrema" (`popup.ts:57-60`) — corregido.
- [x] El texto "banda 95% (n=4 balotajes)" coincide con el reporte.
- [x] La banda se presenta como incertidumbre del modelo (n=4), no margen muestral.

## D. Gráfica del popup (`popup.ts`)

- [x] Barras de 1ª vuelta normalizadas sobre el máximo, rotuladas "% sobre candidatos".
- [x] La barra dividida usa `pred_esp_r2`/`pred_cep_r2` (suman 100 exacto → llena el ancho).
- [x] **`comp` ahora deriva de la banda** (`cruza=(lo<50 && hi>50)`, `popup.ts:80-82`) — verificado en vivo en BELLO: "incierta (la banda cruza el 50%)" en vez de "holgada". Coherente con `lectura`.
- [x] El desempate usa **`p>=50`** (`popup.ts:86`), alineado con `ganador_pred` — corregido.
- [~] Valores faltantes: `Math.max(2,…)` aún dibuja un sliver de 2% para 0% (rótulo numérico lo aclara); irrelevante ahora que no hay features nulas.
- [x] Gráfica con `role="img"` + `aria-label` descriptivo (`popup.ts:62-66`) — añadido.

## E. Cortes de clase del coroplético (`capa.ts`)

- [x] `rPronostico` divergente centrado en 50%; cortes **42/48/52/58 simétricos**.
- [x] Banda de empate **48–52%** coincide con el filtro del toggle (`main.ts:67`).
- [x] Los colores salen de **`paleta.ts` (`DIVERG`)** (`capa.ts:8,17-21`) — centralizado.
- [x] Cortes de abstención 35/45/55/65 interpretables y monótonos.
- [x] Etiquetas de leyenda describen el rango real. **Nota:** la leyenda muestra una clase **"others"** (el `defaultSymbol`) que ya no usa ninguna feature (ver H3).

## F. Coherencia con los reportes (no inventar)

- [x] Punto 50.2%, banda [37,63], **P(victoria) 51%/49%** rastreables a `fase5_6_pronostico.md:27,31,32`.
- [x] La corrección de sesgo OOS (−1.8pp → 50.2%) está documentada (`fase5_6:27`).
- [x] n=4 balotajes análogos (2010/14/18/22) coincide con `limites_publicos.md` y `conciencia_metodologica.md:43`.
- [x] Los 5 clusters de `rClusters` coinciden **exactamente** con los `cluster_label` del GeoJSON.
- [~] El motor desplegado (parsimonioso) está documentado en reportes; **no verificable desde el dato** cuál motor generó la columna (sin metadato `motor`).

## G. Comunicación estadística honesta

- [x] No se confunde P(victoria) con cuota de voto (se muestran ambas, etiquetadas).
- [x] El promedio municipal ya **no** se presenta como nacional (corregido).
- [x] Precisión decimal consistente (`pred_esp_r2` 1 decimal; popup entero, etiquetado).
- [x] Redondeo de borde resuelto: `p>=50` alinea popup y `ganador_pred` (caso 50.0).
- [~] `toFixed(0)` del split puede sumar 101% en valores `x.5` exactos (latente, raro) (ver H4).

---

## Hallazgos

| # | Sev | Ubicación (archivo:línea) | Hallazgo | Recomendación |
|---|-----|---------------------------|----------|---------------|
| 1 | 🔴 | `web/public/data/pronostico_2026.geojson` **y** `web/dist/data/…` | **GeoJSON corrupto en disco:** JSON válido hasta el byte 1.693.686 + **429.469 bytes nulos (`\x00`)** de relleno (archivo 2.123.241 B; +25% de peso). `json.load` de Python falla ("Extra data"); `JSON.parse` también fallaría sobre los bytes crudos. **El dev server de Vite lo enmascara** (sirve 1.693.686 B limpios → la capa carga 1.121 features en vivo), pero `dist/` lleva el relleno: **un host estático normal (nginx, Pages, S3) serviría los nulls → mapa roto en producción.** | Corregir `web_data.py` para **escribir con truncado** (abrir en modo `'w'`, no `'r+'`) o `Path.write_text(json)`; regenerar `public/` y `dist/`; verificar `stat -c%s` == longitud JSON. Añadir un check de integridad a la compuerta. |
| 2 | 🟡 | `pronostico_2026.geojson` (`cod 56001`, `56004`) | **2 features con `dane=null`**: San Andrés isla y Providencia (archipiélago). No rompen el render, pero quedan sin código DANE oficial — riesgo en joins/exportes posteriores. | Asignar el DANE correcto (88001 / 88564) en el crosswalk, o documentar por qué van sin DANE. |
| 3 | 🔵 | `capa.ts:15` + leyenda | La leyenda muestra una clase **"others"** (el `defaultSymbol` gris) que **ninguna** feature usa (todas caen en 0–100). Artefacto cosmético. | Quitar `defaultSymbol` del `rPronostico` (o `legendEnabled:false` para ese símbolo) para que no aparezca "others". |
| 4 | 🔵 | `popup.ts:46-47` | El split usa `toFixed(0)` en `esp`/`cep`: con cuotas exactas `x.5` puede mostrar 51%+50%=101% de ancho (raro; los datos tienen 1 decimal y suman 100). | Redondear de forma complementaria (`cep=100-round(esp)`) para que siempre sumen 100. |

**Resumen del eje:** los fixes numéricos son **correctos y trazables** (1.121 municipios sin exterior, 50.2% mediana, [37,63], P 51%, popup coherente). El único bloqueante nuevo es **operacional, no de contenido**: el GeoJSON quedó con relleno de bytes nulos que Vite tolera pero que **romperá el mapa en un host estático**. H1 debe corregirse antes de desplegar `dist/`.
