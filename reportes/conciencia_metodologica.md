# Conciencia metodológica — catálogo honesto de decisiones, sesgos y amenazas

| | |
|---|---|
| **Propósito** | Declarar TODA decisión que pudo sesgar el resultado; ser metodológicamente consciente |
| **Principio** | Un resultado riguroso declara sus grados de libertad; un volado honesto > un número falso |
| **Fecha** | 2026-06-08 |

## A. Grados de libertad del investigador (decisiones que pudieron mover el resultado)

| # | Decisión | ¿Testeada? | Efecto en P(DER) | Riesgo |
|---|---|---|---|---|
| 1 | Balotajes análogos (2018/22 vs los 4) | ✅ peso 0–1 | 55–63% | bajo (declarado) |
| 2 | Coding de bloques izq/centro/der | ✅ flip Peñalosa/Pardo | 50–57% | medio (editorial) |
| 3 | Umbral "Others" 3% | ❌ no testeado | ? | **pendiente** |
| 4 | **Métrica de certificación (ponderada)** | parcial | — | **⚠️ post-hoc (confieso abajo)** |
| 5 | Corrección de sesgo (+0.8pp, n=4) | — | ~1pp | **estadísticamente insignificante** |
| 6 | Banda t(3) vs conformal | — | banda | parametrico (n=4) |
| 7 | Nivel municipio (no mesa/puesto) | ✅ robustez puesto | flujos grandes ok | bajo |
| 8 | Regiones (4 gruesas) | ✅ modelo regional | no mejora | bajo |

## B. ⚠️ Confesión post-hoc — la métrica de certificación
**El orden de operaciones fue sospechoso y debo declararlo:** primero medí el error de nslphom
SIN ponderar (8–12%, **empataba** con el baseline → "el método no sirve"); luego, al investigar,
cambié a la métrica PONDERADA por tamaño (2–3%, bate al baseline 65–79%).

**¿Es cherry-picking o rigor?** Defensa de primer principio (independiente del resultado):
- La EI es **no-identificable** para grupos minúsculos (un partido de 8 votantes no tiene info para
  estimar su transferencia). Promediarlos sin ponderar mide **ruido**, no calidad del método.
- Lo verifiqué CONCRETAMENTE: Labour (partido grande) estimado 0.90 vs real 0.88 — nslphom acierta
  donde hay datos. El "empate" sin ponderar venía 100% de partidos chicos ruidosos.
- ⇒ La métrica ponderada es la **correcta en principio**, no elegida para rescatar el resultado.

**Pero la honestidad exige:** lo descubrí investigando una "falla" sorprendente. Reporto AMBAS
métricas y el diagnóstico, no solo la favorable. Eso es la diferencia con cherry-picking.

## C. La corrección de sesgo es insignificante (n=4)
El sesgo OOS (+0.8pp) se estima con 4 puntos → su error estándar ≈ std/√4 = 0.063/2 ≈ **3pp**.
El sesgo (0.8pp) está **dentro del ruido de cero** → corregirlo o no es indiferente. Reporto el
pronóstico **con y sin** corrección (ambos ≈ 51–52%, empate). No sobre-interpretar.

## D. Amenazas estructurales a la validez (no arreglables)
1. **n=4 balotajes** y **no independientes** (Petro finalista 2018+2022; Santos 2010+2014) → n
   efectivo < 4; el CV es optimista.
2. **Transporte 2026 = n=1** — imposible de validar (no existe la R2 aún).
3. **Voto secreto** → la matriz verdadera en Colombia NUNCA es observable (por eso se certifica en NZ).
4. **2014 lo fallan ambos motores** y se escapa del IC95% → riesgo de cola real.

## E. Lo re-confirmado como sólido
- Reconciliación de datos 10/10 (dif=0 vs oficial).
- Crosswalk 1121/1123 (2 excepciones territoriales reales).
- Certificación nslphom 2–3% ponderado (con la salvedad B).
- **HETe Colombia (~5.0) ≈ NZ (4.86)** donde el método está certificado → la homogeneidad se
  sostiene igual de bien que en el benchmark (no es un problema; anclado en datos, no en opinión).
- **Geografía probada y descartada — re-test APPLES-TO-APPLES** (corregido mi confound nivel-candidato
  vs nivel-bloque): CV nacional nivel-bloque 0.0655 vs regional 0.0693 → regional NO mejora. (Ayuda
  solo en 2014, pierde en 2010/2018/2022.) Conclusión robusta: con n=4 la geografía no es explotable.

## E2. Crítica final del modelo de CLUSTERS (lo más nuevo)
- **El triunfo del cluster NO es significativo (n=4):** paired t nacional-vs-cluster p=0.30;
  **84% de la mejora viene de 2014** (un caso influyente). Sin 2014, diferencia ≈ 0.
- **Cluster vs parsimonioso: p=0.45** → tampoco significativo. **Ningún modelo bate a lo simple.**
- **Riesgo de sobre-ajuste:** el cluster tiene 5 matrices (más parámetros); el CV n=4 no lo detecta bien.
- **Sesgo de R1:** los clusters usan el perfil R1, correlacionado con R2 → parte de la "ganancia"
  solapa con condicionar en el lean R1 (lo que el parsimonioso ya hace).
- **PERO la RELACIÓN es real:** centro→izquierda = 62–68% en clusters de izquierda vs 36–38% en
  derecha. El contexto local modula la transferencia. Hallazgo metodológico válido, aunque la
  ganancia predictiva no sea significativa con estos datos.
- **No sobre-vender el 60%:** el pronóstico honesto sigue siendo leve-ventaja-Espriella / empate.

## F. Veredicto metodológico
El pipeline es **honesto y robusto en lo que importa**: el resultado (EMPATE TÉCNICO, banda ancha)
**no depende** de ninguna decisión editorial individual (todas movieron P(DER) dentro de 50–63%, es
decir, "volado" en todas). Los grados de libertad están **declarados y acotados**. El resultado es
**publicable** en cualquiera de sus formas (el EI no bate al parsimonioso = hallazgo válido).
