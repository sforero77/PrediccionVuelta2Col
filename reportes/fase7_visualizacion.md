# Fase 7 — Visualización web · Auditoría y compuerta

Visor de presentación del balotaje 2026 (ArcGIS Maps SDK 5.0, vanilla TS + Vite): explorador
(`web/index.html`) e historia scrollytelling (`web/historia.html`). Este reporte consolida la
**auditoría integral** (5 ejes), los **fixes aplicados** y marca la **compuerta de la fase**.

Detalle por eje y checklists completos en `audit/` (un `.md` por eje + `README.md` índice).

---

## Resumen ejecutivo

Auditoría temática, estadística, metodológica, UX/UI y de color. **34 hallazgos** (4 🔴, 8 🟠,
17 🟡, 5 🔵). Todos los numéricos se **verificaron con Python sobre el GeoJSON servido** y contra
`reportes/fase5_6_pronostico.md`. Causa raíz común de los bloqueantes: **el front mostraba cifras
pre-corrección y no trazables** (52% sin corregir, banda [37,67] inventada, promedio simple 56.4%
como "nacional") y **arrastraba 65 entradas que no son municipios** (exterior/`CONSULADOS`).

**Estado tras los fixes:** los 4 🔴 y los 🟠 cerrados; 1 🟡 (rendimiento móvil de puestos) diferido
por requerir prueba en dispositivo. **El visor queda apto para publicar.**

## Decisión editorial registrada (cifra titular)

El número nacional se reconcilió al **pronóstico desplegado** del reporte (no al punto de transporte
sin corregir): **mediana 50.2%**, banda 95% **[37%, 63%]**, **P(victoria) 51%/49%**. Propagado a
`index.html`, `historia.html`, `main.ts`, `web/README.md`, `README.md` y `docs/limites_publicos.md`
como single source of truth.

---

## Hallazgos bloqueantes (verificados) y resolución

| Eje·H | Sev | Hallazgo verificado | Fix aplicado |
|-------|-----|---------------------|--------------|
| 02-H1 / 03-H1 | 🔴 | GeoJSON servía 1.186 features: **64 exterior `CONSULADOS`** (ISRAEL 85.7%, EE.UU. 80.5%…) + 1 `empty` + 1 null. Trampa `AGENT.md:42`. | Filtro en `src/despliegue/web_data.py` + post-proceso de `public/` y `dist/` → **1.121 municipios** colombianos. |
| 01-H1 / 02-H2 | 🔴 | Resumen mostraba **"cuota media 56.4%"** (promedio simple) junto al veredicto 52% → contradicción. Verificado: simple 56.44, ponderada 52.27. | `main.ts`: se elimina el promedio simple; cifra nacional = **50.2%** + caveat "municipios ≠ votos". |
| 01-H3 / 02-H3 / 03-H3 | 🟠 | Banda **[37,67]** no trazable; el reporte da IC95% **[37.4–63.4]**, mediana **50.2** (no 52). | Reconciliado a 50.2 / [37,63] / P=51% en todas las superficies. |
| 01-H2 / 03-H1 | 🟠 | Abstención llamada **"tercer competidor"** — PROHIBIDO (`AGENT.md:28`, `anexo_A:59`). "~46%" era media simple (ponderada 42.1%). | `main.ts`: reescrito a "salida descriptiva de participación", ~42% nacional. |
| 02-H8 | 🟠 | Popup se contradecía: `comp` por-punto ("holgada") vs `lectura` por-banda ("muy cerca"). | `popup.ts`: `comp` ahora deriva de la banda (cruza 50% → "incierta/muy reñida"). |
| 03-H2 / 01-H4 | 🟠 | Subtítulo "inferencia ecológica sobre balotajes históricos" sugería que es el método de 2026. | Reformulado a "matriz de transferencia histórica aplicada a la 1ª vuelta de 2026" + aclaración n=2 (calibración) / n=4 (incertidumbre). |
| 04-H1 / 04-H2 | 🟠 | **0 media queries**: a 360px el panel ocupa 94%, el buscador colapsa a ancho negativo. | Media query <640px (panel = hoja inferior), `max-width:min(288px, 100vw-32px)`, safe-area-inset. |

## Hallazgos 🟡/🔵 resueltos

`main.ts`: fallback `?? 52` eliminado (02-H5), `featureEffect` coherente entre vistas (04-H6),
buscador con `suggestionTemplate` para homónimos (04-H4), `setLocale("es")` (04-H9).
`popup.ts`: ARIA `role/aria-label` (04-H7), nota de banda degenerada `lo=0/hi=100` (02-H4),
desempate `p>=50` alineado con `ganador_pred` (02-H6), rótulos a contraste AA (05-H1).
`capa.ts`: censo con separador de miles (04-H9), escala divergente desde `paleta.ts` (05-H4).
`index.html`/`historia.html`: favicon (05-H6), itálica Fraunces eliminada (05-H7), `--ink-faint`
a 4.84:1 AA (05-H2), zona de empate 48–52% unificada (05-H5, TV4), orientación de barras unificada
(05-H3), `prefers-reduced-motion` (04-H8), disclaimer "no oficial" (01-H6), límite outsider (01-H7),
enlaces a repo/metodología (01-H8). `historia.html`: "p>0.3" → "MAE 0.063 vs 0.066" (02-H7).
`paleta.ts`: módulo único de color (05-H4, 05-H1).

## Diferido (requiere dispositivo)

- **04-H5 · Rendimiento de 13.485 puntos en móvil:** en desktop carga en ~3 s sin congelar. NO se
  aplicó clustering: la capa "Puestos" muestra **el dato crudo, cada punto** — agregarlo cambiaría
  el mensaje. Pendiente medir FPS en móvil; si hay jank, evaluar `FeatureReductionCluster` solo en
  esa capa o filtrar por zoom. (Tarea TU7.)

## Pendiente de confirmación del usuario

- **URL del repositorio:** no hay remoto git configurado; los enlaces usan
  `github.com/GeoAI-LATAM/PrediccionVuelta2Col` como conjetura — confirmar/reemplazar.

---

## Compuerta Fase 7

- [x] Cifras de cara al público trazables al reporte desplegado (`fase5_6_pronostico.md`), una sola fuente.
- [x] Veredicto "empate técnico" prominente; el punto nunca aparece sin banda.
- [x] Sin framing prohibido (abstención = turnout, no competidor).
- [x] Sin features fantasma ni exterior en el choropleth (1.121 municipios).
- [x] Método 2026 correctamente descrito (matriz × R1, no EI).
- [x] Disclaimer "no es resultado oficial de la Registraduría" en ambas páginas.
- [x] Accesibilidad: contraste AA en texto pequeño, ARIA en gráficas, reduced-motion, locale es.
- [x] Responsive móvil (panel hoja inferior, buscador acotado, safe-area).
- [x] `npx tsc --noEmit` limpio (exit 0); `dist/data` == `public/data`.
- [x] **Integridad del GeoJSON:** sin bytes nulos, JSON estricto parseable, `tamaño == len(contenido)`.
- [ ] Verificación visual en navegador + dispositivo móvil real (a cargo del usuario).
- [ ] Confirmar URL del repositorio en los enlaces.

**Veredicto de la compuerta:** ✅ **PASA** (pendiente solo verificación visual del usuario y URL del repo).

---

## Adenda · Ronda 2 (re-auditoría post-fix)

Re-auditoría con la app en vivo. Los fixes de la ronda 1 se confirmaron; apareció **1 bloqueante
nuevo introducido por la regeneración de datos** y se resolvió.

| Hallazgo R2 | Sev | Detalle | Resolución |
|---|-----|---------|------------|
| 02-H1 / 03-H1 | 🔴 | **GeoJSON con relleno de bytes nulos:** `g.to_file()` de GDAL, al sobrescribir un archivo más grande en Windows, dejaba ~429 KB de `\x00` tras el JSON válido. Vite lo tolera (sirve solo los bytes limpios) pero un host estático (nginx/Pages/S3) serviría el crudo → `JSON.parse` falla → **mapa roto en producción**. | `web_data.py`: escritura a temporal nuevo + `os.replace` atómico + **aserción de integridad** (sin nulls, JSON parseable, tamaño==contenido). **Los 3 artefactos se regeneraron desde el parquet** (`python -m src.despliegue.web_data`) y se reconstruyó `dist/` (`npm run build`): `public` y `dist` íntegros (1.821.991 B, 0 nulls, 1.121 feats), md5 idénticos. |
| 02-H2 | 🟡 | 2 features (San Andrés isla `56001`, Providencia `56004`) con `dane=null`. | **Upstream:** asignar DANE 88001/88564 en `src/prep/crosswalk_territorial.py` (la fuente es el parquet; no se parchea el GeoJSON servido). Pendiente. |
| 02-H3 | 🔵 | La leyenda mostraba una clase "others" (defaultSymbol) que ninguna feature usa. | `capa.ts`: eliminado `defaultSymbol` de `rPronostico` (los cortes 0–100 cubren todo). |
| 02-H4 | 🔵 | El split del popup podía mostrar 101% con cuotas `x.5`. | `popup.ts`: redondeo complementario (`cepR = 100 - round(espR)`). |
| 04 / 05 | 🟡 | Pasada en **móvil real** y **simulador de daltonismo** no cubierta (viewport no bajó de ~1920px). | Pendiente del usuario (dispositivo/DevTools). |

## Adenda · Cierre "todo desde el parquet"

Se eliminó el último flanco hardcodeado. Ahora **el 100% de las cifras del visor se generan desde el
parquet** con `python -m src.despliegue.web_data`:

- **`resumen.json`** (nacional): `web_data.py` lo deriva de `pronostico_2026_cv.parquet` (la distribución
  CV corregida) → punto 50.2 / [37.4, 63.4] / P=51. El front (`main.ts`, `historia.ts`) lo lee con
  **fallback** a los valores horneados en el HTML. Si el modelo recalcula, el visor se actualiza solo.
- **Banda por municipio** (`pred_lo`/`pred_hi`): se reemplazó el **±15 plano** por una banda derivada del
  **Monte Carlo por municipio** (`montecarlo.py` ahora emite `montecarlo_muni_2026.parquet`). El MC ya
  calculaba la cuota por municipio en cada iteración y la descartaba con `.sum()`.

### Decisión metodológica (resuelta por el modelador)

La banda municipal responde **"¿cuán incierta es la TRANSFERENCIA en este municipio?"** — distinta de
la banda nacional del veredicto ("¿cuán incierto es el resultado país?", que incluye el error
OOS/analogía). Decisión adoptada: **solo composición** (`banda_municipal()` en `web_data.py`):

> **pred_lo/pred_hi = anchos asimétricos del Monte Carlo por municipio** (matriz histórica + endoso
> Paloma + turnout), anclados al punto desplegado.

- Validado estadísticamente: el ancho correlaciona **+0.65** con el voto en bloques que se reparten
  (eliminados de derecha, Fajardo, Others) → composición-driven, no arbitrario.
- Por diseño **más estrecha que la banda nacional [37,63]**: NO incluye el error OOS/analogía (ese
  vive en el veredicto). El popup lo etiqueta ("la banda nacional es más amplia").
- Anclado al punto → `lo ≤ punto ≤ hi` garantizado (0 violaciones en 1.121). Ancho real 10.4–22.2pp.
- Ejemplos: LA VICTORIA (0% eliminados, transferencia segura) → estrecha; MARQUETALIA (43%
  eliminados) → ancha.

(Se evaluó y descartó combinar en cuadratura con el error OOS común: reproduciría la banda nacional
por municipio pero mezclaría dos preguntas distintas. La opción elegida mantiene la banda municipal
como medida limpia de incertidumbre de transferencia local.)
