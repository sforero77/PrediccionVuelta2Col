# Estado del plan CRISP-DM y ruta crítica

| | |
|---|---|
| **Fecha de corte** | 2026-06-07 (T-14 del 21-jun) |
| **Restricción dominante** | D2: publicar **antes del 21-jun**. ~14 días. |
| **Regla** | Sin pasar la compuerta de una fase, no se avanza. |

---

## Estado por fase

| Fase | Estado | Compuerta |
|---|---|---|
| **1 · Negocio** | ✅ Sellada | Pasada (docs en `docs/`) |
| **2 · Datos** | 🟡 ~90% | Casi pasada (ver abajo) |
| **3 · Preparación** | 🔴 No iniciada | — |
| **4 · Modelado** | 🔴 No iniciada | La más exigente |
| **5 · Evaluación** | 🔴 No iniciada | Go/no-go de publicación |
| **6 · Despliegue** | 🔴 No iniciada | — |

### Compuerta 2 (Datos) — checklist real

- [x] **Totales reconcilian** — 2014 dif=0; 2018/2022 ≈ oficial; 2026 censo exacto.
- [x] **Snapshot final** — 2026 verificado (mdhm 2026-05-31); históricos = escrutinio consolidado.
- [x] **Códigos string + encoding** — DIVIPOL con ceros izq.; UTF-8/cp1252 resueltos.
- [~] **Censo entre rondas** — 2018 ✓, 2026 ✓; **falta 2014/2022**.
- [~] **Join geometría↔resultados** — depende del crosswalk (es realmente Fase 3; ver nota crítica).

> **Veredicto Compuerta 2:** se puede declarar PASADA para la ruta crítica de *modelado*
> (la calibración corre sobre código DIVIPOL, que ya reconcilia). Lo que falta (censo 2014/2022,
> join geométrico) pertenece a Fase 3/6 y **no bloquea** arrancar la preparación.

---

## 🔑 Análisis de ruta crítica (lo "bien crítico")

### Hallazgo que DES-bloquea el cronograma
El crosswalk **DIVIPOL→DANE NO está en la ruta crítica del pronóstico.**
- El modelado (EI + parsimonioso) corre sobre el **código DIVIPOL**, compartido por
  2014/2018/2022/2026 (cobertura 99.9–100%). La alineación inter-año **ya existe** por código.
- El mapa final 2026 usa la **geometría 2026**, que ya trae `cod_reg` **y** `cod_dane`.
- ⇒ El crosswalk a DANE solo se necesita para mapas de años históricos (display, Fase 6),
  no para pronosticar. **Se difiere.** Esto libera la ruta crítica.

### Cadena crítica al 21-jun (lo que SÍ bloquea publicar)

```
[✅ Datos unificados]
      │
      ▼
[🔴 Fase 3 prep]  Others(<3%) · alinear márgenes R1/R2 por municipio (IPF) ·
      │           normalizar nombres candidato · dim eleccion          (esfuerzo BAJO-MEDIO)
      ▼
   ┌──┴───────────────────────────────┐
   ▼                                   ▼
[🔴 Motor parsimonioso]          [🔴 Setup R/EI + Compuerta 4]
   cuotas R1→R2                   nslphom(lphom) o PyEI · reproducir ei.Datasets
   RÁPIDO · BAJO RIESGO           LENTO · ALTO RIESGO DE TIEMPO
   = RED DE SEGURIDAD             = el "plus" que debe ganar el backtest
   │                                   │
   └──────────────┬────────────────────┘
                  ▼
        [🔴 Fase 5 backtest]  calibrar 2018→predecir R2 2022 (ahora también 2014, 2010)
                  │            el de menor MAE se despliega; empate → parsimonioso
                  ▼
        [🔴 Fase 6]  transporte lp_apriori · Monte Carlo · renormalizar a válidos ·
                     P(victoria) · mapas (geometría 2026 trae el puente a DANE)
```

### Los dos riesgos de tiempo reales
1. **Entorno R + `nslphom` + Compuerta 4** (reproducir errores publicados de `ei.Datasets`):
   es la pieza más arriesgada en 14 días. El entorno R **no existe aún**; decisión `rpy2` vs PyEI
   pendiente (Fase 4).
2. **Crosswalk de 2010** (Access, código municipal compuesto) si se quiere sumar ese balotaje.

### Recomendación de secuenciación (honra D2)
1. **Asegurar el parsimonioso primero** (días 1–3): garantiza un resultado publicable con banda
   pase lo que pase. Es la red de seguridad explícita del plan (R1/SC-1).
2. **Fase 3 en paralelo** (Others, alineación de márgenes, nombres): barata, sobre DIVIPOL.
3. **EI time-boxed** (días 3–10): si Compuerta 4 no pasa a tiempo → se publica el parsimonioso
   (resultado válido por diseño). No arriesgar la publicación por el "plus".
4. **2010/2006 → parquet**: pista paralela; sumar solo si no compite con la cadena crítica.
5. **Despliegue + mapas** (días 10–14): Monte Carlo, renormalización, P(victoria), H3.

---

## Decisiones pendientes que afectan la ruta crítica
- [ ] **Puente EI: `rpy2` (R, frontera LP) vs PyEI (Python, bayesiano).** Define el setup de Fase 4.
      Preferencia del plan: `rpy2`. Riesgo de tiempo: instalar R + lphom en Windows.
- [ ] **¿Sumar 2010 a la calibración?** Mejora el backtest pero cuesta el crosswalk Access.
- [ ] **Censo 2014/2022** para abstención (salida descriptiva separada; no bloquea el ganador).

## Próximo paso recomendado
Cerrar Fase 2 con su reporte de compuerta y **arrancar Fase 3 (preparación) + el motor
parsimonioso en paralelo** — es el camino de menor riesgo hacia una publicación garantizada.
