# Anexo A — Fundamento metodológico y bibliografía
## Evaluación inicial de herramientas y técnicas (apoyo a Fase 1)

| | |
|---|---|
| **Proyecto** | Pronóstico balotaje presidencial Colombia 2026 |
| **Rol** | Anexo de la Fase 1 (CRISP-DM): justificación de método y stack |
| **Versión** | 1.0 |

> Principio rector: **replicar el protocolo del campo, proponer lo mínimo.** Las decisiones de método están ancladas a evidencia publicada, no a criterio propio.

---

## 1. Encuadre del problema

El objetivo es **pronosticar** la segunda vuelta (pre-evento). Esto se descompone en dos capas, y la distinción es el corazón metodológico del proyecto:

- **Capa 1 — Calibración (terreno sólido).** Estimar matrices de transferencia R1→R2 en balotajes **pasados**, donde **ambas rondas se observan**. Es el ejercicio estándar de inferencia ecológica, con método validado sobre cientos de elecciones.
- **Capa 2 — Transporte (el riesgo, aislado y declarado).** Llevar esas matrices a 2026, ajustándolas por endosos y analogía. Aquí vive **todo** el riesgo del pronóstico.

**Corrección clave (validada):** la inferencia ecológica estima las celdas internas de una tabla R×C cuando se observan **ambos márgenes** (R1 y R2). En 2026 solo se observa R1, así que **la EI corre únicamente en calibración**; el pronóstico de 2026 es **aplicación de una matriz asumida × R1**, no inferencia ecológica.

---

## 2. El motor: qué se usa y por qué

### Inferencia ecológica, familia de programación lineal (primario de calibración)
Sobre el benchmark `ei.Datasets` (>550 elecciones con la matriz real conocida), tres métodos lideran: **`nslphom`** (programación lineal), **`ecolRxC`** (estructura latente) y **`ei.MD.bayes`** (bayesiano R×C). Dentro de la familia LP, `nslphom` supera consistentemente a `tslphom`, y este a `lphom`. `nslphom` es, además, **al menos tan preciso como el mejor enfoque estadístico, más rápido y más simple**, y corrige la tendencia a estimaciones extremas (0/1) de otros métodos de programación.

- **Decisión:** `nslphom` (paquete `lphom` en R) es el motor primario de calibración. `ecolRxC` y `ei.MD.bayes` para **triangular**.

### Modelo parsimonioso (co-primario, por evidencia)
Un estudio sobre 128 elecciones presidenciales (44 países) + 287 ejecutivas en Brasil muestra una relación fuerte entre las cuotas de R1 de los punteros y el resultado de R2, y —crucial— **mejora limitada de los modelos sofisticados** sobre uno parsimonioso. Razones: R1 ya incorpora características de candidato/campaña; la abstención sube ligeramente entre rondas; los rezagados necesitan una porción grande del voto restante; los votantes de los perdedores rara vez son lo bastante homogéneos para voltear la elección.

- **Decisión:** el modelo parsimonioso (cuotas R1→R2) se eleva a **co-primario**. El EI-transporte debe **superarlo en backtest** para justificarse (SC-1).

### Lo descartado
- **Deep learning:** fuera. El cuello de botella es n_efectivo (≈2 balotajes análogos), no n_municipios; sin UQ honesta, caja negra, y pierde el objeto valioso (la matriz interpretable). La frontera 2024–2025 del problema es LP y estructura latente, **no** redes neuronales.
- **Series temporales:** error de categoría. T≈3 elecciones no es una serie; R1→R2 es una **transición transversal**, no dinámica temporal.

---

## 3. Cuantificación de incertidumbre (UQ)

- **Familia LP:** la UQ se obtiene **explotando los residuos del modelo** (Romero, Pavía et al. 2020) — **no** por draws del posterior. Solo el bayesiano (`ei.MD.bayes` / PyEI) produce posteriores.
- **Triangulación = robustez, no UQ.** Los tres métodos comparten el supuesto de homogeneidad; sus errores correlacionan. Su acuerdo es **chequeo de robustez**, no una banda de incertidumbre calibrada.
- **Propagación del pronóstico:** por **simulación Monte Carlo** sobre (UQ de la matriz + UQ del transporte + UQ del turnout). No se denomina "posterior" salvo que el motor sea bayesiano.

---

## 4. Endosos: mecanismo establecido (sin doble conteo)

La matriz histórica ya incorpora **implícitamente** cómo se comportaron endosos pasados. Sumar una capa aditiva de endosos 2026 sobre esa base contaría el canal dos veces.

- **Mecanismo correcto (validado):** la función **`lp_apriori`** del paquete `lphom` permite introducir **proporciones de transición a priori ponderadas por confianza**. El endoso 2026 entra como **proporción a priori con peso**, mezclada con la matriz histórica — como desviación informada, no como término aditivo.

---

## 5. Abstención: turnout, no competidor

En un balotaje a dos, gana quien tenga más **votos válidos**. La abstención **no "gana"**; influye solo por **movilización diferencial** entre rondas (qué electorado se aparece más). 

- El modelo trata el **cambio de turnout entre rondas**, replicando el tratamiento explícito de **entradas/salidas del censo** (nuevos electores) de Romero et al. (2020).
- El mapa de abstención/legitimidad (heredado del encuadre original) se conserva como **salida descriptiva separada**, fuera de la predicción del ganador.

---

## 6. Convenciones (replicadas del campo)

- **Agrupación "Others":** candidatos/partidos por debajo de ~3% se agrupan en "Others" (práctica estándar, Klima et al.; Pavía). Fija las dimensiones R×C de la matriz.
- **Composicional:** las cuotas suman 1 (incluida abstención). Se modela dentro de la matriz (filas suman 1) o vía ILR — nunca OLS independiente por candidato.
- **Renormalización a válidos:** la condición de triunfo es 50%+1 de **votos válidos**; las cuotas predichas (que incluyen abstención) se renormalizan sobre válidos antes de declarar ganador.

---

## 7. Stack y decisión de puente

| Capa | Herramientas |
|------|--------------|
| Estimación EI (núcleo) | **R**: `lphom` (`nslphom`, `lp_apriori`), `ecolRxC`, `eiPack` (`ei.MD.bayes`) |
| Parsimonioso / transporte / simulación | Python: `statsmodels`, `NumPy` (Monte Carlo), `pandas`, `geopandas` |
| Puente | `rpy2` (R↔Python) **o** PyEI (bayesiano nativo Python, top-3 pero no la frontera LP) |
| Datos / salida | GeoParquet → ArcGIS Pro; MapLibre GL (web) |

> **Decisión pendiente (menor):** puente `rpy2` + orquestación Python (mantiene la frontera LP) **vs.** flujo 100% Python con PyEI (más cómodo, leve pérdida de precisión). A resolver en Fase 4.

---

## 8. Bibliografía núcleo

1. **King, G.** (1997). *A Solution to the Ecological Inference Problem.* Princeton UP. — Fundacional.
2. **Rosen, Jiang, King & Tanner** (2001). EI bayesiano R×C. *Statistica Neerlandica* 55:134–156.
3. **Greiner & Quinn** (2009). EI R×C: bounds, correlations, flexibility. *JRSS-A* 172:67–81.
4. **Plescia & De Sio** (2018). Evaluación de métodos R×C con verdad conocida (foco en cobertura de intervalos). *Quality & Quantity* 52:669–683.
5. **Romero, Pavía, Martín & Romero** (2020). Incertidumbre por residuos; presidencial francesa 2017 R1→R2. *J. Applied Statistics* 47:2711–2736. — Precedente directo y base de la UQ.
6. **Pavía** (2022). `ei.Datasets` — 550+ elecciones con verdad de terreno. *Social Science Computer Review* 40:247–260.
7. **Pavía & Romero** (2024). `tslphom`/`nslphom` (programación lineal). *Sociological Methods & Research* 53(3):800–829. — Motor de calibración.
8. **Pavía & Romero** (2024). Estimación simétrica R×C + `lp_apriori`. *JRSS-A* 187(4):919–943. — Mecanismo de endosos.
9. **Pavía & Thomsen** (2024). `ecolRxC`, estructura latente. *Political Science Research and Methods.*
10. **[Pendiente de cita exacta]** Modelo parsimonioso de pronóstico de balotajes sobre 128 elecciones presidenciales (44 países) + 287 ejecutivas en Brasil; mejora limitada de especificaciones sofisticadas. *(Working paper alojado en CEPESP — verificar autores/año/venue antes de publicar.)*

> **Pendiente honesto:** la referencia 10 se usa por su **contenido verificado**, no por una cita cerrada. Cerrar autores/año/venue antes de cualquier publicación pública (GeoAI LATAM).
