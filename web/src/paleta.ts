// Paleta única del proyecto — fuente de verdad de los colores de candidato y de la escala
// divergente del coroplético. Mantener sincronizada con las variables CSS --der/--izq/--neutral
// de index.html y historia.html (mismos valores).

// Colores de identidad (UI: popup, leyendas textuales).
export const COLOR = {
  der: "#c0392b",      // De la Espriella (derecha)
  izq: "#2166ac",      // Cepeda (izquierda)
  neutral: "#8a857a",
  paloma: "#9b59b6",   // Paloma Valencia (1ª vuelta)
  fajardo: "#8a857a",  // Fajardo (1ª vuelta)
  ink: "#e6e2da",
  dim: "#a7a195",
} as const;

// Escala divergente del coroplético (RGBA 0–255), centrada en 50%. El rojo/azul "fuertes"
// del mapa (#b2182b/#2166ac) NO son los mismos que el rojo UI (#c0392b): endpoints de rampa
// vs acento de interfaz. Se documentan juntos aquí para que no diverjan por accidente.
export const DIVERG = {
  izqFuerte: [33, 102, 172],   // #2166ac
  izqMedio:  [103, 169, 207],  // #67a9cf
  empate:    [237, 233, 224],  // #ede9e0
  derMedio:  [239, 138, 98],   // #ef8a62
  derFuerte: [178, 24, 43],    // #b2182b
} as const;
