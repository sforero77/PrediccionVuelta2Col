# 02 · Auditoría estadística

> **Objetivo:** verificar que cada número, barra, banda y agregado que la UI muestra es
> **correcto, bien calculado y honestamente comunicado** — y que la incertidumbre nunca se
> pierde en la traducción de modelo a pantalla.

**Superficie:** `web/src/main.ts` (resumen/queries), `web/src/popup.ts` (gráfica + Arcade),
`web/src/capa.ts` (cortes de clase), `web/public/data/*` (datos fuente).
**Contraste:** `reportes/fase5_6_pronostico.md`, `reportes/validacion_compuertas.md`.

> **Estado:** ✅ verificado con Python sobre el GeoJSON servido (1.186 features) **y en navegador**. **2 🔴 · 2 🟠 · 4 🟡.**
> Datos numéricamente limpios (suma=100 exacta, banda contiene el punto en el 100% de casos),
> pero con **2 features fantasma** y **agregados nacionales mal calculados/mal etiquetados**.

---

## A. Integridad de los datos fuente (`public/data/`)

- [~] `pronostico_2026.geojson` tiene 1.186 features **pero solo 1.184 son municipios reales**: idx 1121 (`cod_mpio:"empty"`, nombre `null`, todo `null`) e idx 1160 (`88540 LUXEMBURGO / CONSULADOS`, datos `null`) (ver H1).
- [~] Campos requeridos presentes en las 1.184 features válidas; **null en las 2 fantasma** (`pred_*`, `esp_r1`, `cep_r1`, `abstencion_pct`, etc. = null).
- [x] `pred_esp_r2 + pred_cep_r2 = 100` **exacto** en todas las features válidas (desviación máx = 0.0).
- [x] `pred_lo ≤ pred_esp_r2 ≤ pred_hi` se cumple en el **100%** (0 violaciones).
- [~] Porcentajes en [0,100], sin NaN; **pero hay null silenciosos** (las 2 fantasma) y **bandas degeneradas** (`pred_lo=0` en 32 features, `pred_hi=100` en 41) (ver H4).
- [x] Códigos territoriales **string con ceros a la izquierda** (`cod_mpio:"01001"`, `dane:"05001"`); 0 duplicados.
- [ ] **Consulados/exterior NO excluidos:** `88540 CONSULADOS` se cuela como feature (con datos null) en vez de excluirse con criterio (ver H1).
- [x] `puestos_2026.geojson`: **13.485 puntos** exactos; censo total **39.999.929 ≈ 40M**; 0 geometrías null; lon/lat en rango Colombia.

## B. Resumen nacional dinámico (`main.ts`)

- [x] El conteo `pred_esp_r2 > 50` usa umbral 50 consistente; verificado: **765 municipios** > 50 (de 1.184 válidos).
- [ ] **La "cuota media" es promedio SIMPLE de municipios = 56.4%**, presentado como dato nacional junto al veredicto de 52% → distorsión grave. La ponderada por votantes es **52.6%** (≈ el punto) (ver H2 / eje 01-H1).
- [ ] El fallback `?? 52` (`main.ts:50`) **enmascara fallos**: si la query estadística devuelve sin features, muestra "52.0" inventado en vez de "—" (ver H5).
- [~] "Gana en N de 1.186" — el `total` = `queryFeatureCount()` = **1.186** (incluye las 2 fantasma); el conteo coherente sería **de 1.184** (ver H1).
- [ ] El número **sí contradice** el veredicto sin explicarlo: 765/1.184 (65% de municipios) + "media 56.4%" leen como ventaja amplia, no como empate (ver H2).

## C. Banda de confianza e incertidumbre

- [ ] La banda nacional **[37,67] NO proviene de `reportes/fase5_6`** (que da IC95% [37.4–63.4]); el 67 superior no es trazable a ese cómputo (ver eje 01-H3 / H3 aquí).
- [x] En el popup, la banda `pred_lo–pred_hi` se dibuja a escala 0–100 (`left:${lo}%`, `width:${hi-lo}%`, `popup.ts:53`).
- [x] La línea del 50% en la barra del popup está exactamente en `left:50%` (`popup.ts:54`).
- [~] El texto "banda 95%" está **hardcodeado** ("Rango = banda 95% (n=4 balotajes)", `popup.ts:58`); coincide con el nivel declarado en reportes, pero no se deriva del dato servido.
- [x] Lógica "cruza el 50%": `IIf(lo>50 || hi<50,'con ventaja','...cruza el 50% — muy cerca')` (`popup.ts:74`) es correcta.
- [x] La banda se presenta como incertidumbre del modelo (n=4), no como margen muestral de encuesta.

## D. Gráfica del popup (`popup.ts`)

- [x] Barras 1ª vuelta normalizadas sobre el **máximo** y rotuladas "% sobre candidatos" (`popup.ts:37-38`).
- [x] Los 4 candidatos (Espriella, Cepeda, Paloma, Fajardo) cubren el grueso; no hay categoría "Otros" en el popup (se omite, aceptable).
- [x] La barra dividida usa `pred_esp_r2`/`pred_cep_r2` y, como suman 100 exacto, llena el ancho.
- [~] `toFixed(0)` en el split (`popup.ts:47-48`): valores `x.5` pueden mostrar 51%+50%=101% visual (raro, pero posible con .5 exactos). Verificar bordes.
- [ ] El clasificador `comp` (`m=|p-50|*2`; m<4 reñida, m<12 competida, m<25 cómoda, else holgada, `popup.ts:70`) usa **solo el punto**, mientras `lectura` usa **la banda**. Se contradicen: en BELLO (63%) el popup muestra en vivo "**muy cerca** (la banda cruza el 50%)" y "Carrera **holgada**" en la misma frase (ver H8).
- [~] `Math.max(2, (pct/max)*100)` (`popup.ts:19`) dibuja un sliver de 2% incluso para 0% — el rótulo numérico "0.0%" lo aclara, pero visualmente engaña levemente.

## E. Cortes de clase del coroplético (`capa.ts`)

- [x] `rPronostico` es divergente centrado en 50% (empate al centro neutro).
- [x] Cortes **42/48/52/58 simétricos** respecto a 50 — sin sesgo visual.
- [x] La banda "empate" 48–52% **coincide** con el filtro del toggle (`pred_esp_r2 >= 48 AND <= 52`, `main.ts:63`) — mismo umbral en mapa y filtro.
- [x] Cortes de abstención 35/45/55/65 interpretables y monótonos.
- [x] `rR1` **sí se usa** (en `historia.ts:4`, vista `data-view="r1"`); no es código muerto. Cortes 30/45/55/70 coherentes.
- [x] Las etiquetas de leyenda describen el rango real ("Empate (48–52%)", "Cepeda fuerte (<42%)", etc.).

## F. Coherencia con los reportes (no inventar)

- [x] Punto 52.0% rastreable a `fase5_6_pronostico.md:26`.
- [x] Backtest EI 0.063 vs simple 0.066 (`historia.html:126-127`) coincide con `fase5_6_pronostico.md:18`.
- [x] n=4 balotajes (2010, 2014, 2018, 2022) coincide con `limites_publicos.md:17`.
- [x] 5 clusters de `rClusters` coinciden **exactamente** con los `cluster_label` del GeoJSON (Bastion Cepeda 219, Competido leve-izq 339, Derecha+centro 316, Bastion Espriella 306, Derecha-eliminada 4).
- [ ] La **banda [37,67]** del visor no coincide con la IC95% [37,63] del reporte (ver H3).
- [~] No localicé respaldo en `reportes/` para el "**p>0.3**" del backtest (`historia.html:129`); el reporte lo describe como "dentro de ε / empate en MAE" — verificar el p-valor (ver H7).

## G. Comunicación estadística honesta

- [x] No se confunde P(victoria) con cuota de voto en los textos del visor.
- [ ] **Promedio municipal (56.4%) presentado como nacional** sin avisar (ver H2).
- [~] Precisión decimal: el punto se muestra como "~52%" / "52.0%" / "56.4%" (1 decimal en datos, todos 1 dígito ✓), pero el popup usa enteros (`toFixed(0)`) y el resumen 1 decimal — mezcla tolerable.
- [~] Redondeo de borde: **PUERTO ESCONDIDO** tiene `pred_esp_r2=50.0` y `ganador_pred="DE LA ESPRIELLA"`, pero el popup (`p>50`) diría "**Cepeda** lidera (50%)" → el campo y el popup se contradicen en el empate exacto (ver H6).
- [x] Las estadísticas recalculadas en vivo (conteo, media) son consistentes con el GeoJSON (verificado: 765 y 56.4%).

---

## Hallazgos

| # | Sev | Ubicación (archivo:línea) | Hallazgo | Recomendación |
|---|-----|---------------------------|----------|---------------|
| 1 | 🔴 | `pronostico_2026.geojson` idx 1121, 1160 — **visible en navegador** | **2 features fantasma con todos los campos `null`**: una `cod_mpio:"empty"` sin nombre y `88540 LUXEMBURGO / CONSULADOS`. Se renderizan en gris y **aparecen como la clase "others" en la leyenda en vivo**; inflan el "de 1.186" y, si se hace clic, el popup dibuja barras 0%/banda 0 y título vacío (", "). | Excluir ambas del GeoJSON publicado (filtrar `pred_esp_r2 IS NULL` y `cod_mpio` exterior `88xxx`/`"empty"` en el export). El conteo correcto es **1.184**; así desaparece "others" de la leyenda. |
| 2 | 🔴 | `main.ts:48-53` | El "Resumen nacional" muestra **"cuota media 56.4%"** (promedio **simple** de municipios) como cifra nacional, junto al veredicto de 52% — contradicción visible de ~4.4pp. La ponderada por votantes (52.6%) es la correcta. | Usar `outStatistics` ponderado por `votantes` (o calcular en cliente) → ~52.6%, **o** etiquetar "promedio de municipios, no del país". |
| 3 | 🟠 | `index.html:76`, `historia.html:158`, `main.ts:54` | Banda **[37,67]** no reconciliable con la IC95% del motor desplegado (`fase5_6:32` → [37.4–63.4]). (Espejo de eje 01-H3; aquí desde el ángulo del dato/cómputo.) | Recalcular la banda desde el parquet/CV y propagar un único valor a UI y docs. |
| 4 | 🟡 | `pronostico_2026.geojson` (32+41 features) | **Bandas degeneradas:** `pred_lo=0` (32) y `pred_hi=100` (41) producen popups con rango "[0]–[100]" en municipios pequeños — honesto pero ilegible/extraño. | Clampear visualmente o anotar "incertidumbre máxima (municipio pequeño)" cuando la banda toque 0/100. |
| 5 | 🟡 | `main.ts:50` | `(... ?? 52).toFixed(1)`: una query estadística vacía-pero-exitosa muestra **"52.0" fabricado** en vez de degradar a "—". | Cambiar el fallback a `"—"` cuando `attributes?.m` sea null. |
| 6 | 🟡 | `pronostico_2026.geojson` (PUERTO ESCONDIDO) + `popup.ts:73` | `pred_esp_r2=50.0` con `ganador_pred="DE LA ESPRIELLA"`, pero el popup (`IIf(p>50,...)`) lo describe como **Cepeda** líder. Campo y popup se contradicen en el empate exacto. | Definir el desempate (≥50 vs >50) de forma única y aplicarlo en el dato y en el Arcade. |
| 7 | 🟡 | `historia.html:129` | El "**Empate (p>0.3)**" del backtest no aparece como tal en `reportes/` (descrito como "dentro de ε"). Cifra sin respaldo rastreable claro. | Anclar el p-valor a un reporte o reformular a "diferencia dentro del margen (MAE 0.063 vs 0.066)". |
| 8 | 🟠 | `popup.ts:69-74` (**verificado en navegador**) | El popup se **contradice a sí mismo**: `comp` clasifica por el punto (BELLO 63% → "Carrera **holgada**") mientras `lectura` evalúa la banda (cruza el 50% → "**muy cerca**"). Resultado en vivo: *"…la banda cruza el 50% — muy cerca. Carrera holgada."* "Holgada" contradice el mensaje de empate justo donde la banda dice que es incierto. | Derivar la competitividad de la **banda**, no del punto (p. ej. si `lo<50<hi` forzar "muy reñida/competida"), para que `comp` y `lectura` no se contradigan. |

**Resumen del eje:** el dato numérico es **internamente limpio** (suma=100 exacta, banda contiene el punto 100%, clusters y cortes consistentes), pero falla en los **agregados nacionales** (media simple 56.4% como "nacional", banda 67 no trazable) y arrastra **2 features fantasma**. H1 y H2 son bloqueantes.
