# Límites del pronóstico — declarados a la vista

> Este pronóstico da el **suelo estructural** del balotaje 2026, con **incertidumbre honesta**.
> No es una predicción puntual disfrazada de certeza. Léase con su banda.

## El resultado, en una línea
**De la Espriella es favorito por un margen mínimo (mediana 50.2% de los válidos, calibrada por CV;
P(victoria) ≈50/50 — 51 vs 49, un volado con n=4), pero con solo 4 balotajes análogos en la historia,
el resultado es estadísticamente un EMPATE TÉCNICO que no se puede llamar con confianza.** Banda 95%:
~[29%, 72%] (t-Student gl=3, ver `decisiones/ADR-003`).

## Los 6 límites (ninguno escondido)

1. **n=1 de transporte.** El método se calibra con rigor en balotajes pasados (donde ambas vueltas
   se observan), pero **llevar esa matriz a 2026 se valida con una sola analogía** — es anécdota,
   no muestra. Toda la incertidumbre vive aquí, y por eso la banda es ancha **a propósito**.

2. **Solo 4 balotajes análogos** (2010, 2014, 2018, 2022). Lo probamos: ni geografía, ni clusters,
   ni métodos sofisticados reducen la incertidumbre — **el límite es el dato, no el modelo**
   (cambiar de método mueve <1pp; la incertidumbre del dato es ~6pp). Confirmado por dos métodos
   independientes (leave-one-out y jerárquico): la banda es irreducible con esta historia.

3. **2014 lo fallan TODOS los modelos.** La remontada de Santos (movilización atípica + transferencia
   direccional) escapa de todos los métodos. Un *cisne* así en 2026 está fuera de alcance.

4. **Candidato outsider.** De la Espriella es ultraderecha *outsider*, no derecha tradicional. La
   transferencia histórica de la derecha puede no pegársele igual — riesgo declarado, banda más ancha.
   (Por el otro lado, Cepeda SÍ es continuidad directa de Petro/Pacto Histórico → ese lado es más firme.)

5. **Sin encuestas.** El modelo es puramente estructural (resultados pasados). NO captura la coyuntura
   de las tres semanas de campaña (debates, escándalos, momentum). Eso entra como banda ancha.

6. **La sofisticación no supera a lo simple.** El modelo de inferencia ecológica NO bate
   significativamente al baseline parsimonioso (cuotas R1 renormalizadas). Eso es un resultado
   válido y honesto: a veces lo simple es lo correcto.

## Lo que SÍ es sólido (no todo es incertidumbre)
- **Datos:** reconciliados al 100% vs el oficial (6 elecciones, 2006–2026).
- **Método:** certificado contra datos de verdad conocida (NZ/Escocia, error 2–3%).
- **Dirección:** todos los métodos coinciden en leve ventaja De la Espriella (mediana 50.2%).
- **Geografía real:** descubrimos clusters políticos (Pacífico=Cepeda, interior=Espriella) con
  transferencias distintas — un hallazgo válido, aunque no mejore la predicción significativamente.

## Cómo leer el mapa
`pred_esp_r2` = cuota predicha de De la Espriella sobre válidos por municipio (punto). El **color
divergente en 50%** muestra dónde lidera cada uno. **El número nacional es un punto con banda
[29,72]** — el mapa muestra el patrón, no una certeza.

## Reproducibilidad
Todo el pipeline corre desde el crudo con semilla fija. Código abierto (GeoAI LATAM).
Decisiones metodológicas y sesgos declarados en `reportes/conciencia_metodologica.md`.
