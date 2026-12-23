<div align="center">

# 🗳️ Balotaje 2026 · Pronóstico territorial

### Segunda vuelta presidencial de Colombia — **De la Espriella vs. Cepeda** · 21 de junio de 2026

**Un pronóstico municipal y reproducible, que enseña su margen de error en vez de esconderlo.**
De los resultados de 1ª vuelta + matrices de transferencia de votos aprendidas en balotajes históricos,
a una distribución por municipio → departamento → nación.

[🌐 **Visor en vivo**](https://prediccion-vuelta2-col.vercel.app/) · [📖 **Cómo se hizo**](https://prediccion-vuelta2-col.vercel.app/historia.html) · _Proyecto de **GeoAI LATAM** · español-first_

</div>

---

## Pronóstico contra resultado (21-jun-2026)

[🎯 **Ver el examen completo**](https://prediccion-vuelta2-col.vercel.app/resultado.html) (`web/resultado.html`)

| | Pronóstico (13-jun) | Resultado real |
|---|---:|---:|
| Cuota de De la Espriella entre los dos | **50,2 %** (banda 95 %: 29,3–72,1) | **50,5 %** |
| Ganador | volado, 51 contra 49 | De la Espriella por 250.830 votos |
| Municipios con el ganador acertado | — | **1.159 de 1.184** (97,9 %) |
| Error mediano por municipio | — | 2,9 puntos (2,4 ponderado por votos) |

El error nacional fue de 0,29 puntos, pero no porque cada región saliera bien: el modelo le dio a De la Espriella
de más en el Pacífico, el Caribe y el sur (Nariño +5,0, Putumayo +4,0, Cauca +3,7, Atlántico +3,6) y de menos en el
oriente andino (Norte de Santander −2,5, Casanare −1,8, Santander −1,4), y los errores se cancelaron casi del todo:
sumados por votos dejan 1 punto de más, que es lo que absorbió la corrección de −1,8 aplicada solo al nacional (el
mapa municipal va sin corregir). La segunda
vuelta polarizó más de lo que supuso la transferencia histórica: esa es la corrección para el próximo balotaje.

Resultado real: preconteo final de la Registraduría (99,99 % de mesas), tal como lo publica colombia.com, porque
resultados.registraduria.gov.co ya no responde; el escrutinio coincidió con el preconteo en un 99,997 %. Se
reproduce con `python src/validacion/resultado_real.py` (baja y guarda en caché) y `--comparar` (escribe
`salida/pronostico_vs_resultado.{json,csv}` y `web/public/data/validacion.json`).

## El resultado, en una línea (lo que dijo el pronóstico)

> ### ⚖️ EMPATE TÉCNICO
> **De la Espriella 50.2%** · banda 95% **[29% – 72%]** · **P(victoria) ≈ 50/50** (51 vs 49)
>
> Es el favorito *nominal* por un margen mínimo, pero con **solo 4 balotajes análogos** en la historia
> la incertidumbre es irreducible: **no se puede llamar con confianza.** Hoy es, esencialmente, un volado.

| Métrica | Valor | Nota |
|---|---|---|
| **Cuota De la Espriella** | **50.2 %** | mediana del transporte calibrado por CV |
| **Banda 95 %** | **[29 % – 72 %]** | t-Student (gl = 3) — ancha *a propósito* (n = 4) |
| **P(victoria)** | **≈ 50 / 50** | 51 vs 49: ese 1% cabe dentro del error, no se debe tomar en serio |
| **Territorio** | lidera en **723 / 1 121** municipios | pero *ganar municipios ≠ ganar votos* (el voto se concentra en ciudades) |

> 🔒 **Disclaimer:** pronóstico estadístico **independiente** de GeoAI LATAM. **NO** es un resultado
> oficial de la Registraduría. Es un modelo estructural, no una encuesta ni un conteo.

---

## Cómo se llega al número

El pronóstico **no es inferencia ecológica directa**: es una **matriz de transferencia histórica**
(aprendida con EI donde *sí* se observan ambas rondas) **aplicada** al voto de 1ª vuelta de 2026.

```mermaid
flowchart TD
    H["📚 Balotajes históricos<br/>2018 · 2022<br/>(ambas rondas observadas)"] -->|"Inferencia ecológica<br/>(nslphom en R)"| M["🔢 Matriz de transferencia<br/>R1 ➜ R2"]
    A["🗳️ 1ª vuelta 2026<br/>votos por municipio"] --> B
    M -->|"promedio ponderado<br/>de 4 balotajes análogos"| B["⚙️ Transporte<br/>matriz × R1, municipio a municipio"]
    B --> C["📊 Agregado nacional<br/>52.0 %"]
    C -->|"− 1.8 pp sesgo OOS<br/>(validación cruzada, leave-one-out)"| D["🎯 Punto corregido<br/>50.2 %"]
    D -->|"Monte Carlo<br/>t-Student gl = 3 · n = 4"| E["📈 Banda 95 %<br/>[29 % – 72 %]"]
    E --> F["⚖️ EMPATE TÉCNICO<br/>P ≈ 50 / 50"]

    classDef der fill:#c0392b,stroke:#8e2820,color:#fff;
    classDef izq fill:#2166ac,stroke:#163f6e,color:#fff;
    classDef key fill:#15140f,stroke:#8a857a,color:#f3efe7;
    class D,F key;
```

### La matriz de transferencia (a dónde va cada bloque)

Promedio ponderado de los 4 balotajes análogos — **es exactamente la matriz que el visor muestra y la que produce el número**:

| Bloque de 1ª vuelta | → De la Espriella | → Cepeda |
|---|:---:|:---:|
| Finalista derecha (su propio voto) | **97 %** | 3 % |
| Finalista izquierda (voto de Cepeda) | 3 % | **97 %** |
| **Paloma Valencia** (derecha eliminada) | **83 %** | 17 % |
| **Fajardo** (centro) | 31 % | **69 %** |
| Otros | 3 % | 97 % |

**La cadena de un vistazo:** `44.5%` (1ª vuelta, sobre candidatos) **+ reparto de eliminados** → `52.0%` (transporte) **− 1.8 pp** (sesgo histórico) → **`50.2%`** → banda t(3) → **`[29 – 72]`**.

---

## Por qué la banda es tan ancha (y no la estrechamos)

```mermaid
flowchart LR
    N["Solo 4 balotajes<br/>análogos en la historia"] --> S["σ estimada sobre n = 4<br/>(muy incierta)"]
    S -->|"t-Student, NO Normal<br/>(colas anchas)"| W["Banda 95 %<br/>[29 – 72]"]
    W --> V["La banda cruza el 50 %<br/>ampliamente: no se puede llamar"]
    classDef k fill:#15140f,stroke:#8a857a,color:#f3efe7;
    class V k;
```

- La desviación se estima sobre **n = 4** → usar **t-Student (gl = 3)** en vez de Normal es *lo honesto*
  (la Normal subestima las colas). Decisión registrada en [`docs/decisiones/ADR-003`](docs/decisiones/ADR-003-banda-t-student.md).
- **P = 51 % es ruido:** el punto está a 0.2 pp de la mitad (`z = 0.03`); el dígito de unidades no es informativo.
  Por eso se publica como **«≈ 50 / 50, un volado con n = 4»**.
- Las **bandas por municipio** (popups) salen de un **Monte Carlo de composición** anclado al mismo motor del punto.

---

## Arquitectura del sistema

Dos mundos: un **pipeline analítico en Python** que produce artefactos, y un **visor web** que los lee
directo desde almacenamiento de objetos. Cero datos pesados en el servidor del sitio.

```mermaid
flowchart LR
    subgraph SRC["📥 Fuentes · Registraduría 2006-2026"]
        RAW["DBF · Access · SQLite<br/>MMV · CSV · SPA"]
    end
    subgraph PY["🐍 Pipeline (Python)"]
        direction TB
        I["ingest → prep<br/>(crosswalk, márgenes)"] --> CAL["calibración EI<br/>(nslphom · 2018/2022)"]
        CAL --> TR["transporte + CV<br/>+ Monte Carlo"]
        TR --> GP["geoparquet + web_data<br/>(artefactos display-ready)"]
    end
    subgraph R2["☁️ Cloudflare R2"]
        OBJ["pronostico_web.parquet<br/>matrices.json · resumen.json<br/>departamentos · puestos (geojson)"]
    end
    subgraph WEB["🌐 Visor · Vercel"]
        SDK["ArcGIS Maps SDK JS 5.0<br/>ParquetLayer ➜ FeatureLayer<br/>1 121 municipios · 13 485 puestos"]
    end

    RAW --> I
    GP -->|"subir a R2"| OBJ
    OBJ -->|"HTTP range requests + CORS"| SDK
    CODE["💻 web/ · HTML · TS · CSS"] -->|"git push ➜ build Vite"| SDK

    classDef r fill:#15140f,stroke:#8a857a,color:#f3efe7;
    class OBJ,SDK r;
```

**Regla de oro del despliegue:**

| Cambias… | Se publica con… |
|---|---|
| **Código del front** (HTML/TS/CSS) | `git push` → Vercel reconstruye |
| **Datos / cifras** (parquet, json) | re-correr el pipeline + **subir a R2** (ver [`REGENERAR_Y_SUBIR_R2.md`](REGENERAR_Y_SUBIR_R2.md)) |

---

## El visor: cuatro lecturas del mismo territorio

| Vista | Qué muestra | Detalle técnico |
|---|---|---|
| **¿Quién gana?** | Coroplético divergente centrado en 50 % | motor **parsimonioso**, banda por municipio en el popup |
| **Geografía política** | Clusters de perfil de 1ª vuelta (data-driven) | capa **descriptiva**; ya no produce el pronóstico |
| **Abstención** | % de abstención por municipio | salida de legitimidad, separada del pronóstico |
| **Puestos de votación** | 13 485 puntos estilo *firefly* | tamaño = censo; bloom aligerado en móvil |

- **Un solo motor de punta a punta:** mapa = veredicto = matriz mostrada = bandas (**parsimonioso / transporte calibrado por CV**). Los clusters quedan solo como capa "Geografía política".
- **Narrativa:** `/historia.html` es un *scrollytelling* de 8 pasos que explica el proceso —del dato crudo al número— con la matriz y la cadena de cálculo a la vista.

---

## Las 12 dimensiones: qué tener en cuenta

El visor pasó por una **auditoría integral multi-agente adversarial** en 12 dimensiones
(detalle completo en [`reportes/auditoria_integral_fase7.md`](reportes/auditoria_integral_fase7.md)).
**0 hallazgos críticos · 0 `mayor` abiertos.** Esto es lo que hay que cuidar en cada una:

```mermaid
mindmap
  root((Auditoría · 12 dimensiones))
    Contenido
      Temática y honestidad editorial
      Estadística e inferencia
      Metodológica y reproducibilidad
    Experiencia
      UX y usabilidad
      Cartografía y color
      Accesibilidad WCAG 2.1 AA
    Sistema
      Rendimiento
      Datos e integridad R2
      Arquitectura y código
    Entrega
      Seguridad y deploy
      Responsive y móvil
      SEO y social
```

| # | Dimensión | Qué tener en cuenta |
|---|---|---|
| 1 | **Temática / editorial** | El copy nunca debe sobre-vender certeza; "código abierto" exige repo público; toda cifra trazable a su fuente. |
| 2 | **Estadística** | El 50.2 % debe ser reproducible desde **un único** vector de errores OOS; P sin resolución de 1 pp; banda **t(3)**, no Normal. |
| 3 | **Metodológica** | **Un solo motor** (parsimonioso) para mapa + veredicto + bandas; clusters solo descriptivos; ADRs cerrados. |
| 4 | **UX / usabilidad** | Popup, buscador (homónimos + tildes), estados de carga/error, jerarquía clara; el explorador debe ser autosuficiente. |
| 5 | **Cartografía / color** | Escala divergente centrada en 50 %, luminancia equilibrada rojo/azul, empate beige, paleta segura para daltonismo. |
| 6 | **Accesibilidad** | Contraste AA, `:focus-visible`, roles ARIA, `aria-live`, skip-links, `inert`, navegación por teclado. |
| 7 | **Rendimiento** | Cache `immutable` de assets, compresión en R2, *lazy* de capas pesadas, bloom de puestos liviano en móvil. |
| 8 | **Datos / integridad** | DANE oficial completo, sin nulos, bandas válidas (`lo ≤ punto ≤ hi`), R2 auto-consistente. |
| 9 | **Arquitectura / código** | Manejo de error visible, tipado del SDK, DRY, sin código muerto, constantes nombradas. |
| 10 | **Seguridad / deploy** | Headers (`nosniff`, `X-Frame-Options`, `Referrer-Policy`), nada de secretos, R2 con CORS correcto. |
| 11 | **Responsive / móvil** | Gaveta inferior con scroll real (scroll ≠ elemento animado), controles que no tapen, touch limpio. |
| 12 | **SEO / social** | `og:image` rasterizado (PNG), `og:description` fiel al método, metadatos completos. |

> La auditoría se corrió con **orquestación multi-agente** (decenas de agentes en paralelo, cada
> hallazgo verificado adversarialmente); el método está documentado en el reporte de Fase 7.

---

## Estructura del repositorio

```text
src/                 Pipeline analítico (Python)
   ├─ ingest/           Descarga y crudo (Registraduría 2006–2026)
   ├─ prep/             Crosswalk territorial, márgenes, finalistas
   ├─ calibracion/      Inferencia ecológica (nslphom) sobre 2018/2022
   ├─ transporte/       Matriz histórica → 2026 · CV · Monte Carlo · t(3)
   ├─ geografico/       Clusters data-driven (capa descriptiva)
   └─ despliegue/       geoparquet.py + web_data.py → artefactos para R2
web/                 Visor (ArcGIS Maps SDK JS 5.0 + Vite)
   ├─ index.html        Mapa interactivo (4 vistas + gaveta móvil)
   ├─ historia.html     Scrollytelling del método (8 pasos)
   └─ src/              config · capa · main · historia · popup · paleta (TS)
docs/                Fundamento + anexos + decisiones (ADR-001/002/003)
reportes/            Un .md por fase + auditorías (integral_fase7, metodológica…)
audit/               Plantillas de auditoría por dimensión
REGENERAR_Y_SUBIR_R2.md   Cómo regenerar datos y subirlos a R2
AGENT.md             Guía operativa del proyecto
```

---

## Decisiones de arquitectura (ADR)

| ADR | Decisión |
|---|---|
| [001](docs/decisiones/ADR-001-unidad-de-estimacion.md) | **Unidad de estimación** = municipio |
| [002](docs/decisiones/ADR-002-motor-ei-python-vs-r.md) | **Motor EI** = `nslphom` en R vía puente Python→Rscript |
| [003](docs/decisiones/ADR-003-banda-t-student.md) | **Banda** = t-Student(gl = 3), no Normal — *lo honesto* para n = 4 |

---

## Cómo correr el pipeline

```bash
# 1) Entorno (Python 3.13 + numpy/pandas/geopandas/pyarrow/scipy; EI en R: nslphom)
conda env create -f environment.yml   # o: pip install -r requirements.txt

# 2) Pipeline analítico (desde el crudo)
python -m src.transporte.transporte_relativo   # transporte + CV + banda t(3)
python -m src.transporte.montecarlo            # bandas por municipio (Monte Carlo)
python -m src.despliegue.geoparquet            # GeoParquet (motor parsimonioso, DANE)
python -m src.despliegue.web_data --local      # artefactos web-ready desde locales

# 3) Visor
cd web && npm install && npm run dev   # local · npm run build para producción
```

> Regenerar cifras ⇒ **re-subir los parquet/json a R2** para que el sitio en vivo cambie
> (ver [`REGENERAR_Y_SUBIR_R2.md`](REGENERAR_Y_SUBIR_R2.md)). El front entra solo con `git push`.

---

## Límites y supuestos

- **El modelo da el suelo estructural, no la coyuntura** (sin encuestas).
- **Lo simple es difícil de batir:** la inferencia ecológica **no supera** al baseline parsimonioso
  en el backtest (MAE 0.063 vs 0.066, empate) — *un resultado válido, no un fracaso.*
- **Riesgo `outsider`:** la transferencia histórica de la derecha puede no replicarse con un candidato
  atípico; 2014 (remontada de Santos) lo fallan **ambos** motores.
- **Trazabilidad:** las 6 elecciones (10 rondas R1+R2) están reconciliadas 10/10 contra el resultado
  oficial; diferencia cero.

---

<div align="center">

**Pronóstico estadístico independiente · GeoAI LATAM**
_No es un resultado oficial de la Registraduría Nacional._

</div>
