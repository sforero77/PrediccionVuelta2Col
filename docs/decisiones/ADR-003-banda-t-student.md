# ADR-003 · Banda de incertidumbre con t-Student(gl=3), no Normal

| | |
|---|---|
| **Estado** | 🟢 ACEPTADA — 2026-06-13 |
| **Contexto** | Auditoría integral Fase 7 (hallazgos M2 + E1/E2) |
| **Afecta** | `resumen.json` (banda nacional pública), `src/transporte/transporte_relativo.py`, front |

## Contexto

El intervalo de predicción nacional se construye muestreando alrededor del punto corregido
(50.2%) con la desviación out-of-sample `s_oos = 6.7pp`, **estimada sobre solo n=4 balotajes**
(leave-one-out). La versión desplegada muestreaba de una **Normal**, dando IC95% `[37.4, 63.4]`
(±13pp).

La propia auditoría metodológica del proyecto (`reportes/auditoria_metodologica.md`) ya señalaba
que, con la std estimada sobre n=4, lo correcto es una **t-Student con 3 grados de libertad**, y
la llamaba textualmente *"la honesta"*. La Normal subestima las colas: trata `s_oos` como si fuera
conocida con certeza, cuando se estimó de 4 puntos.

## Decisión

Adoptar la **t-Student(gl = n−1 = 3)** para el muestreo de la banda nacional:

```python
gl = len(TODOS) - 1                                  # 4 balotajes → 3 gl
sim = (punto - sesgo) + s_oos * rng.standard_t(gl, n)
```

Resultado reproducible desde el código (semilla `20260608`, n=20000):

| | Normal (antes) | **t-Student(3)** (ahora) |
|---|---|---|
| Mediana | 50.2% | 50.2% |
| IC95% | [37.4, 63.4] (26pp) | **[29.3, 72.1] (43pp)** |
| P(victoria) | 51% | 51% |

El **favorito no cambia** (ambas dejan a De la Espriella >50%); la banda se ensancha de 26 a 43pp,
reflejando la incertidumbre real de un n=4. Coherente con E2: P=51% se **publica como "≈50/50
(volado, n=4)"** porque el dígito de unidades está bajo el piso de ruido (z=0.03).

## Consecuencias

- La cifra pública es ahora **más ancha y más honesta**; refuerza el mensaje "empate técnico".
- Requiere regenerar `pronostico_2026_cv.parquet` y `resumen.json`, y **re-subirlos a R2** (el sitio
  en vivo lee `resumen.json` desde R2). Front, `og.svg`, `README` y `fase5_6` ya actualizados a
  `[29–72]`.
- La banda **municipal** (popups) es un objeto distinto (Monte Carlo de composición, no la t
  nacional) y NO cambia con este ADR; ver auditoría E3/AR7.

## Alternativa descartada

Mantener la Normal y solo documentarla. Descartada: la t es la recomendación interna explícita y
el costo de adoptarla es bajo. Ningún ADR previo justificaba la Normal (era un default no decidido).
