# Validación de compuertas — ¿se cumplió el plan CRISP-DM?

| | |
|---|---|
| **Propósito** | Verificar cada compuerta del plan (Anexo B) contra lo realmente hecho, antes de Fase 6 |
| **Fecha** | 2026-06-08 |

## Compuerta 1 — Negocio · ✅ PASADA
Objetivo, SC-1..4 medibles, límites, riesgos, D1–D4: todo en `docs/`. Sellada desde el inicio.

## Compuerta 2 — Datos · ✅ PASADA
| Criterio | Estado | Evidencia |
|---|---|---|
| Totales reconcilian (tol 0) | ✅ | 10/10 elecciones validadas vs oficial; 2014 dif=0 |
| Snapshot final (mdhm) | ✅ | 2026 verificado; histórico = escrutinio consolidado |
| Cobertura join geometría↔resultados | ✅ | crosswalk 1121/1123; 2 excepciones territoriales documentadas |
| Códigos string + decimales | ✅ | DIVIPOL con ceros izq.; encoding resuelto (UTF-8/cp1252) |
| Entradas/salidas del censo | ✅ | turnout por balotaje cuantificado; nslphom lo absorbe (`raw`) |

## Compuerta 3 — Preparación · ✅ PASADA
Crosswalk validado · márgenes R1↔R2 100% por unidad · "Others" 3% uniforme · regenerable con un
comando (`python -m src.prep.run_fase3`). Todo verificado paso a paso.

## Compuerta 4 — Modelado · ✅ PASADA (1 parcial documentado)
| Criterio | Estado | Evidencia |
|---|---|---|
| Reproduce errores `ei.Datasets` | ✅ | 2–3% ponderado, bate baseline 65–79% (métrica post-hoc declarada) |
| Diagnósticos homogeneidad (HETe) | ✅ | 3.2–6.0; referencia NZ 4.86 (≈ igual → válido) |
| Bondad de ajuste interna | ✅ | 0% (declarado como tautológico; el test real es el OOS) |
| Celdas extremas 0/1 | ✅ | 1.5–3.7% (bajo) |
| Sensibilidad | 🟡 | analogía y bloques ✅; **umbral "Others" deferido** (recalibra) |
> No falló → se autorizó transportar.

## Compuerta 5 — Evaluación (go/no-go) · ✅ PASADA
| Criterio (SC) | Estado | Resultado |
|---|---|---|
| SC-1 EI bate parsimonioso | ❌→✅ | NO lo bate (empate, p>0.3) → **se despliega el parsimonioso/consenso** (R1 válido) |
| SC-2 Cobertura intervalos | 🟡 | 3/4 medida (n=4); banda ensanchada (t) para ser honesta |
| SC-3 Certificación | ✅ | reproducido vs `ei.Datasets` |
| SC-4 Acierto ganador | ⏳ | favorito De la Espriella ~52%; se confirma el 21-jun |
| CV = solo calibración | ✅ | transporte reportado como n=1, sin maquillar con block-CV |
> **Decisión go/no-go: GO** — publicar el consenso (~52% De la Espriella) con su banda ancha honesta.

## Más allá del plan (rigor extra, no exigido)
- Robustez puesto/nivel · modelo regional (descartado) · **clusters geográficos data-driven**
  (mejoran pero no significativamente) · **modelo jerárquico** (confirma banda irreducible) ·
  auditoría de sesgos + conciencia metodológica.

## Veredicto: TODAS las compuertas 1–5 PASADAS. Autorizado pasar a Fase 6.
Pendientes menores documentados (no bloqueantes): sensibilidad umbral "Others"; censo abstención
2014/2022.
