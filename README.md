# Pronóstico del balotaje presidencial — Colombia 2026

Pronóstico **territorial, reproducible y con incertidumbre explícita** de la segunda
vuelta presidencial (21-jun-2026, **De la Espriella vs. Cepeda**) a partir de los
resultados municipales de primera vuelta (31-may-2026) y matrices de transferencia de
votos estimadas en balotajes históricos (2018, 2022) mediante **inferencia ecológica**.

La salida es una **distribución** (no un punto): P(victoria), cuota y margen con bandas,
por municipio → departamento → nación. Proyecto abierto para **GeoAI LATAM**, español-first.

> **Principio rector:** replicar el protocolo del estado del arte (inferencia ecológica,
> escuela de Valencia), proponer lo mínimo. Cada decisión metodológica anclada a
> bibliografía. **Nada asumido:** todo dato trazable a su fuente.

## Estado actual — PROYECTO COMPLETO (Fases 1–6)

**Pronóstico:** De la Espriella **50.2%** (mediana del transporte calibrado por CV, corregido por
sesgo OOS; favorito por margen mínimo, **P(victoria) ≈50/50** — 51 vs 49, un volado con n=4), pero
con solo 4 balotajes análogos es un **EMPATE TÉCNICO** — banda 95% ≈ [29%, 72%] (t-Student gl=3,
`docs/decisiones/ADR-003`), no se puede llamar.
La inferencia ecológica **no supera** al baseline parsimonioso (resultado válido). Geografía real
(clusters Pacífico=Cepeda / interior=Espriella) pero no mejora significativamente.

**Entregable:** `salida/despliegue/pronostico_2026.parquet` (GeoParquet→ArcGIS) + `docs/limites_publicos.md`.
Todas las compuertas 1–5 pasadas (`reportes/validacion_compuertas.md`); auditoría de sesgos en
`reportes/conciencia_metodologica.md`.

### Orden de ejecución (desde el crudo)
```
python -m src.ingest.estelec_dbf          # 2006 (DBF)
python -m src.ingest.convotoest_access    # 2010 (Access)
python -m src.ingest.estadisticas_sqlite ...  # 2014 (SQLite)
python -m src.model.unificar_historico    # 2018/2022 (MMV) + unifica todo
python -m src.ingest.puestos_2026         # censo+coords 2026
python -m src.prep.run_fase3              # crosswalk, Others, márgenes, finalistas
python -m src.calibracion.calibrar        # EI nslphom (4 balotajes)
python -m src.geografico.calibrar_clusters # clusters geográficos data-driven
python -m src.transporte.transporte_relativo  # transporte + CV + pronóstico
python -m src.despliegue.geoparquet       # GeoParquet final para ArcGIS
```

## Arquitectura metodológica (resumen)

- **Capa 1 · Calibración:** estimar matrices R1→R2 en balotajes pasados (2018, 2022)
  donde **ambas rondas se observan**. Aquí —y solo aquí— corre la inferencia ecológica
  (`nslphom`, triangulada con `ecolRxC` y `ei.MD.bayes`).
- **Capa 2 · Transporte:** llevar la matriz histórica a 2026 vía `lp_apriori`
  (endosos como proporciones a priori ponderadas). El pronóstico 2026 es
  **matriz asumida × R1 observado**, NO inferencia ecológica.
- **Dos motores, el backtest decide:** parsimonioso (cuotas R1→R2) vs. EI-transporte.
  El empate favorece al parsimonioso.

Detalle completo: `docs/fase1_comprension_del_negocio.md`,
`docs/anexo_A_fundamento_metodologico.md`, `docs/anexo_B_suite_validacion.md`.

## Estructura del repo

```
config/        elecciones.yaml  — parametrización año/ronda/nivel + fuentes
docs/          comprensión del negocio + anexos + decisiones (ADR)
src/
  ingest/      descarga y crudo (Registraduría 2026 + histórica)
  model/        esquema estrella extendido (dim eleccion: año/ronda/nivel)
  calibracion/  inferencia ecológica sobre 2018/2022 (Fase 4)
  transporte/   matriz histórica -> 2026 vía lp_apriori (Fase 4)
  simulacion/   Monte Carlo -> P(victoria) (Fase 6)
  display/      capa H3 + mapas GeoParquet -> ArcGIS (Fase 6)
data/          raw / interim / processed  (no versionado; regenerable)
reportes/      un .md por fase con su checklist de compuerta
tests/         validaciones (suite del Anexo B)
```

## Entorno

```powershell
conda env create -f environment.yml   # crea env 'vuelta2col'
conda activate vuelta2col
# Núcleo de inferencia ecológica en R (lphom/ecolRxC/eiPack); puente rpy2 vs PyEI: Fase 4.
```

> Entorno de trabajo actual mientras se crea el dedicado: conda **`geocopilot`**
> (`...\miniconda3\envs\geocopilot\python.exe`), que ya tiene pyarrow+geopandas+pysal.

## Reglas del proyecto

1. **Sin pasar la compuerta de una fase, no se avanza** (CRISP-DM iterativo).
2. Scripts idempotentes y parametrizados (`año`, `ronda`, `nivel`); semilla fija; sin rutas hardcodeadas.
3. Ante cualquier discrepancia de datos: **detenerse y reportar**, no imputar en silencio.
4. Cada fase produce su reporte `.md` con el checklist de compuerta marcado.
