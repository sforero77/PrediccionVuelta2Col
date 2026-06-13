# Auditoría metodológica y estadística — rigor antes de publicar

| | |
|---|---|
| **Objetivo** | Validar críticamente TODO el pipeline; declarar supuestos y amenazas a la validez |
| **Pruebas** | `src/validacion/auditoria_estadistica.py` (corre las pruebas, no solo prosa) |
| **Fecha** | 2026-06-08 |

## Veredicto en una línea
La **base de datos y la calibración son sólidas y validadas**; el **pronóstico es un volado** cuya
incertidumbre, hecha con rigor, **se traga la señal** (n=4 análogos, folds no independientes,
sensible a decisiones editoriales). El resultado honesto es: **no se puede llamar.**

## Auditoría por fase

| Fase | Estado | Validado con | Supuesto / amenaza |
|---|---|---|---|
| 2 Datos | ✅ sólido | reconciliación 10/10 vs oficial (dif=0) | snapshot ACT ≈ final (declarado) |
| 3 Crosswalk | ✅ sólido | 1121/1123 vs MGN; nombres auditados | 2 casos territoriales (Belén Bajirá, Mapiripana) |
| 3 "Others" 3% | 🟡 | aplicado uniforme | **umbral no testeado** (sensibilidad pendiente, recalibra) |
| 4 Calibración EI | ✅ sólido | certificación ei.Datasets 2–3% (bate baseline 65–79%) | homogeneidad (HETe) reportada, no testeada vs umbral |
| 4 Bondad ajuste interna | ⚠️ tautología | "0% error" = LP fija márgenes por construcción | **NO es evidencia de acierto**; el test real es el OOS |
| 4 UQ matriz | ✅ | bootstrap nslphom≈lphom ~4pp | es la componente MENOR |
| 5 Backtest/transporte | 🟡 frágil | CV leave-one-out 4 balotajes | **n=4, folds NO independientes** |
| 6 Pronóstico/banda | 🔴 incierto | intervalo calibrado por CV | **banda real ENORME con t(3)** |

## Pruebas estadísticas corridas (resultados)

**[A] Errores OOS del CV (cuota nacional):** 2010 −0.051, 2014 +0.092, 2018 −0.028, 2022 +0.020.
sesgo≈0 (+0.008), std=0.063, n=4. **Cobertura IC95% empírica = 3/4** (2014 se escapa) → por
debajo del 95% nominal de SC-2.

**[B] Fragilidad n=4 (LA clave):** punto 2026 corregido ≈ 51.2%.
- Banda Normal(1.96): **[38.8%, 63.5%]**
- Banda **t-Student(3 gl): [31.2%, 71.2%]** ← la correcta para std estimada con n=4. P(DER)≈57%.

**[C] Sensibilidad al peso 2010/2014:** P(DER) = 63%(peso0) · 59%(0.25) · 57%(0.5) · 55%(1.0).
Incluir los años viejos acerca a 50/50.

**[D] Fuga en el CV:** folds NO independientes — Petro finalista en 2018 y 2022; Santos en 2010 y
2014 → n efectivo < 4; el CV es **optimista**.

**[E] Sensibilidad del coding de bloques:** reclasificar Peñalosa/Pardo (centro→izq) mueve
P(DER) de 57% a **50%**. La subjetividad editorial pesa ±7pp.

**🐛 Bug detectado y corregido por el audit:** el sesgo se calculaba con peso=1.0 y se aplicaba a
un punto con peso=0.5 (inconsistente). Corregido.

## Amenazas a la validez (declaradas)
1. **n=4 análogos** y **no independientes** → la incertidumbre real es enorme (t-band [31,71]).
2. **Investigador-grados-de-libertad:** peso de años y coding de bloques mueven P(DER) en [50,63].
3. **2014 lo fallan ambos motores** y se escapa del intervalo (movilización atípica).
4. **Bondad de ajuste interna = 0%** es tautológica (LP), no evidencia de acierto.
5. **Sin encuestas**; el transporte es n=1 estructural.

## 🗺️ Auditoría GEOGRÁFICA (¿se usa el espacio? → casi no, y se nota)

El núcleo es **espacialmente ciego**: la EI trata municipios como intercambiables y el transporte
aplica UNA matriz nacional. Prueba (Moran's I, KNN k=8, 1185 municipios, 2022):

| Variable | Moran's I | p | Lectura |
|---|---|---|---|
| Cuota observada | **0.792** | 0.001 | el voto está fuertemente agrupado en el espacio |
| Cuota predicha | 0.810 | 0.001 | la predicción hereda la estructura de R1 |
| **Residual (pred−obs)** | **0.637** | 0.001 | **el error se agrupa por regiones → se PIERDE geografía** |

**Patrón (residual medio por depto):** el transporte SOBREestima la derecha en Nariño (+8.9pp),
Putumayo, Chocó, Cauca (Pacífico/sur, izquierda); y la SUBestima en Antioquia (−4.2pp), Santanderes
(derecha uribista). El modelo **promedia la polarización regional**. El HETe~5 es, en gran parte,
**heterogeneidad geográfica** que el modelo nacional ignora.

**Implicación 2026:** De la Espriella es costeño; Cepeda hereda Pacífico/sur.

### Modelo regional — CONSTRUIDO Y TESTEADO (resultado negativo, valioso)
Se calibró EI por región (4 regiones × 4 balotajes, `src/geografico/`) y se evaluó:
| Métrica | Regional | Nacional | Veredicto |
|---|---|---|---|
| MAE CV (leave-one-out) | 0.069 | 0.063 | ❌ no mejora |
| Moran's I residual (2022) | 0.681 | 0.637 | ❌ no baja |
| Pronóstico 2026 | P(DER)=58%, [30,72] | P(DER)=57%, [31,71] | = empate |

**Regiones ADMINISTRATIVAS: no mejoran** (0.069 vs 0.066) — mezclan municipios políticamente
distintos. PERO **clusters DATA-DRIVEN por perfil R1 (k-means, k=5) SÍ mejoran:**

| | MAE CV (nivel-bloque) |
|---|---|
| Nacional (1 matriz) | 0.0636 |
| Regiones administrativas | 0.0693 ❌ |
| **Clusters perfil R1** | **0.0530 ✅** |

Los clusters recuperan la geografía política real (CL0=Pacífico/Cepeda, CL4=interior/Espriella) y
mejoran sobre todo **2014** (0.108→0.072). **La geografía SÍ es explotable — con regiones definidas
por los datos, no impuestas.** CV apples-to-apples, sin fuga de R2 (clusters por R1=predictor).
Pronóstico cluster: **P(De la Espriella)=60%**, IC95% t(3) [34.9, 67.9] — leve ventaja, banda aún
cruza 50% (n=4). `src/geografico/clusters.py`, `modelo_clusters.py`.

## Recomendaciones (para más rigor)
1. **Reportar la banda con t-Student** (n=4), no Normal → [31,71]. Es lo honesto.
2. **Publicar el rango de sensibilidad** (P(DER) 50–63%) en vez de un solo número.
3. **Correr la sensibilidad al umbral "Others"** (2%/3%/4%, recalibrando) — pendiente.
4. **Testear homogeneidad (HETe)** contra referencia por elección.
5. **Declarar la fuga del CV** y tratar el resultado como "≈ volado", no como 51% preciso.
6. Mantener el **parsimonioso como co-primario** (el EI no lo bate; SC-1).
