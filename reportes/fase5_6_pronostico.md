# Fase 5/6 — Backtest, decisión de motor y PRONÓSTICO 2026

| | |
|---|---|
| **Método** | Transporte por bloques RELATIVOS (FIN_derecha/izquierda), 4 balotajes, CV leave-one-out |
| **Principio** | Puro estadístico — sin endosos de medios ni inflaciones editoriales en el núcleo |
| **Scripts** | `src/transporte/transporte_relativo.py` (CV + Monte Carlo) · `parsimonioso.py` |
| **Fecha** | 2026-06-08 |

## Backtest / decisión de motor (SC-1) — CV leave-one-out (4 balotajes)

| target | MAE transporte | MAE parsimonioso | ganador real | tran acierta | pars acierta |
|---|---|---|---|---|---|
| 2010 | 0.056 | **0.042** | R (Santos) | ✓ | ✓ |
| 2014 | 0.106 | **0.069** | L (Santos) | ✗ | ✗ |
| 2018 | **0.043** | 0.056 | R (Duque) | ✓ | ✓ |
| 2022 | **0.048** | 0.096 | L (Petro) | ✗ | ✓ |
| **medio** | **0.063** | **0.066** | — | **2/4** | **3/4** |

**Veredicto SC-1:** empate en MAE (0.063 vs 0.066, dentro de ε); parsimonioso mejor en ganadores
(3/4 vs 2/4). Por la regla "empate → parsimonioso", **el EI-transporte NO supera al parsimonioso.**
Ambos fallan 2014 (remontada de Santos). **Resultado válido y publicable** (R1 del AGENT.md).

## Pronóstico 2026 — calibrado por CV (intervalo de predicción out-of-sample)

- Punto (transporte 4 balotajes): De la Espriella **52.0%**
- Sesgo OOS del transporte = **+1.8pp** (sobre-estima a De la Espriella); **se RESTA** del punto:
  52.0 − 1.8 = **50.2%**. Errores OOS del CV (predicho−observado, cuota): 2010 −5.5pp · 2014 +10.3pp ·
  2018 −0.9pp · 2022 +3.1pp → media +1.8pp, std(ddof=1) **6.7pp** (E1: única fuente, reproducible
  desde `transporte_relativo.cv_backtest()`).
- Banda 95% con **t-Student(gl=3)**, no Normal: con la std estimada sobre solo n=4 balotajes, la t
  refleja la incertidumbre de muestreo de esa propia std (colas anchas). Decisión en
  `docs/decisiones/ADR-003`.

```
P(De la Espriella gana) = 51%     P(Cepeda gana) = 49%   →  publicado como ≈50/50 (volado, n=4)
Cuota De la Espriella: mediana 50.2%   IC95% [29.3% – 72.1%]  (t-Student gl=3)
```

### **EMPATE TÉCNICO — la banda cruza el 50% ampliamente. Imposible de llamar.**

## Cuantificación de incertidumbre (UQ) — consistente

| Fuente | Magnitud | Notas |
|---|---|---|
| Muestreo (bootstrap matriz) | ~4pp/celda | nslphom 3.98pp ≈ lphom 4.41pp (método no importa) |
| **Transporte out-of-sample (CV)** | **±6.7pp** | **dominante; calibra la banda del pronóstico** |
| Nivel (municipio vs puesto) | 3.5pp ponderado | flujos grandes robustos |

## Límites declarados (a la vista)
1. **n=1 de transporte** (4 balotajes análogos; el 2026 se valida con la misma anécdota).
2. **2014 lo fallan ambos motores** — transferencia direccional + movilización atípica.
3. **Sin encuestas** — suelo estructural; la coyuntura no se captura.
4. La banda [37,63] es ancha **a propósito**: refleja la incertidumbre real, no la oculta.

## Nota de transparencia
La encuesta externa (De la Espriella gana por poco) cae DENTRO de la banda, pero **no guió el
número** — el pronóstico es puro estadístico. Endosos 2026 (Paloma→Espriella) quedan como
**sensibilidad declarada**, fuera del núcleo (`config/bloques_endosos.yaml`).
