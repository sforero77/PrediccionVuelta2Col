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
  // izqFuerte oscurecido para IGUALAR la luminancia del rojo fuerte (en escala de grises
  // #b2182b≈72 y este azul≈74): los cálidos "pesan" más y el mapa parecía más rojo de lo
  // que dice el dato 50.2% (auditoría B1). Antes #2166ac (gris ≈90, más claro que el rojo).
  izqFuerte: [25, 85, 150],    // #195596
  izqMedio:  [103, 169, 207],  // #67a9cf
  empate:    [240, 226, 170],  // #f0e2aa — beige cálido, distinguible del gris del basemap (no lee "sin datos")
  derMedio:  [239, 138, 98],   // #ef8a62
  derFuerte: [178, 24, 43],    // #b2182b
} as const;
