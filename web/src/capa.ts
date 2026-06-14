// Capas del visor: municipios vía ParquetLayer (GeoParquet en R2) renderizado con FeatureLayer
// cliente; departamentos/puestos vía GeoJSONLayer desde R2. Renderers compartidos.
import GeoJSONLayer from "@arcgis/core/layers/GeoJSONLayer.js";
import ParquetLayer from "@arcgis/core/layers/ParquetLayer.js";
import FeatureLayer from "@arcgis/core/layers/FeatureLayer.js";
import SpatialReference from "@arcgis/core/geometry/SpatialReference.js";
import ClassBreaksRenderer from "@arcgis/core/renderers/ClassBreaksRenderer.js";
import UniqueValueRenderer from "@arcgis/core/renderers/UniqueValueRenderer.js";
import SimpleFillSymbol from "@arcgis/core/symbols/SimpleFillSymbol.js";
import SimpleLineSymbol from "@arcgis/core/symbols/SimpleLineSymbol.js";
import { popupRico } from "./popup";
import { DIVERG } from "./paleta";   // escala divergente centrada en 50% (fuente única)
import { DATA, USAR_PARQUET } from "./config";

// Borde municipal con luminancia INTERMEDIA: contrasta sobre rellenos claros (beige) y oscuros
// (rojo/azul fuertes), donde el borde oscuro anterior desaparecía (auditoría A2). Opacidad baja
// para que el mosaico no compita con los rellenos.
const linea = new SimpleLineSymbol({ color: [110, 110, 110, 0.28], width: 0.4 });
export const fill = (c: number[]) => new SimpleFillSymbol({ color: c, outline: linea });

// legendOptions.title: la leyenda muestra nombres humanos, nunca el nombre técnico del campo
export const rPronostico = new ClassBreaksRenderer({
  field: "pred_esp_r2",
  legendOptions: { title: "Cuota predicha de De la Espriella (%)" },
  // sin defaultSymbol: los cortes 0–100 cubren todo el rango; evita la clase "others" vacía en la leyenda
  classBreakInfos: [
    { minValue: 0, maxValue: 42, symbol: fill([...DIVERG.izqFuerte, 0.9]), label: "Cepeda fuerte (<42%)" },
    { minValue: 42, maxValue: 48, symbol: fill([...DIVERG.izqMedio, 0.85]), label: "Cepeda (42–48%)" },
    { minValue: 48, maxValue: 52, symbol: fill([...DIVERG.empate, 0.85]), label: "Empate (48–52%)" },
    { minValue: 52, maxValue: 58, symbol: fill([...DIVERG.derMedio, 0.85]), label: "De la Espriella (52–58%)" },
    { minValue: 58, maxValue: 100, symbol: fill([...DIVERG.derFuerte, 0.9]), label: "De la Espriella fuerte (>58%)" },
  ],
});

export const rClusters = new UniqueValueRenderer({
  field: "cluster_label",
  legendOptions: { title: "Perfil político (clusters por voto de 1ª vuelta)" },
  // sin defaultSymbol: las 5 categorías cubren todos los municipios (evita "others").
  // Colores vivos en eje político (azul→rojo); se diferencian del pronóstico por el matiz
  // levemente distinto (el azul fuerte del pronóstico es más oscuro) + el título de leyenda.
  // "Derecha eliminada" en oliva, fuera del eje rojo-azul (el morado se leía como "mezcla", C1).
  uniqueValueInfos: [
    { value: "Bastion Cepeda (izq)", symbol: fill([...DIVERG.izqFuerte, 0.9]), label: "Bastión Cepeda" },
    { value: "Competido leve-izq", symbol: fill([...DIVERG.izqMedio, 0.85]), label: "Competido (leve izq.)" },
    { value: "Derecha+centro", symbol: fill([...DIVERG.derMedio, 0.85]), label: "Derecha + centro" },
    { value: "Bastion Espriella (der)", symbol: fill([...DIVERG.derFuerte, 0.9]), label: "Bastión De la Espriella" },
    { value: "Derecha-eliminada", symbol: fill([154, 140, 70, 0.9]), label: "Derecha eliminada (atípico)" },
  ],
});

export const rR1 = new ClassBreaksRenderer({
  field: "esp_r1",
  legendOptions: { title: "Cuota De la Espriella · 1ª vuelta (%)" },
  classBreakInfos: [
    { minValue: 0, maxValue: 30, symbol: fill([...DIVERG.izqFuerte, 0.9]), label: "Cepeda fuerte" },
    { minValue: 30, maxValue: 45, symbol: fill([...DIVERG.izqMedio, 0.8]), label: "Cepeda" },
    { minValue: 45, maxValue: 55, symbol: fill([...DIVERG.empate, 0.85]), label: "Parejo" },
    { minValue: 55, maxValue: 70, symbol: fill([...DIVERG.derMedio, 0.85]), label: "De la Espriella" },
    { minValue: 70, maxValue: 100, symbol: fill([...DIVERG.derFuerte, 0.9]), label: "De la Espriella fuerte" },
  ],
});

export const rAbstencion = new ClassBreaksRenderer({
  field: "abstencion_pct",
  legendOptions: { title: "Abstención (% del censo)" },
  // Rampa invertida (claro → oscuro al subir la abstención): convención clásica "más oscuro =
  // más abstención". Nota: en dark mode la abstención alta recede hacia el fondo (auditoría D1);
  // decisión editorial del proyecto.
  classBreakInfos: [
    { minValue: 0, maxValue: 35, symbol: fill([250, 200, 80, 0.92]), label: "< 35%" },
    { minValue: 35, maxValue: 45, symbol: fill([231, 120, 55, 0.88]), label: "35–45% · incluye la media nacional (42%)" },
    { minValue: 45, maxValue: 55, symbol: fill([183, 55, 75, 0.85]), label: "45–55%" },
    { minValue: 55, maxValue: 65, symbol: fill([114, 31, 87, 0.85]), label: "55–65%" },
    { minValue: 65, maxValue: 100, symbol: fill([45, 26, 64, 0.9]), label: "> 65% · abstención crítica" },
  ],
});

// Municipios: el GeoParquet se LEE con ParquetLayer (SDK 5.0 beta, desde R2) y se RENDERIZA con un
// FeatureLayer cliente — ParquetLayer beta no rinde bien todos los renderers; FeatureLayer sí.
// Validado en desktop y móvil. Es async: ParquetLayer.load() lo es.
export async function crearCapaMunicipios(renderer: any = rPronostico) {
  if (!USAR_PARQUET) {
    // escotilla: GeoJSON desde R2 (requiere subir pronostico_2026.geojson junto al parquet)
    return new GeoJSONLayer({
      url: DATA.municipios.replace("pronostico_web.parquet", "pronostico_2026.geojson"),
      title: "Balotaje 2026", renderer, popupTemplate: popupRico(),
    });
  }
  const pq: any = new ParquetLayer({
    urls: [DATA.municipios],
    geometryType: "polygon",
    spatialReference: new SpatialReference({ wkid: 4326 }),
  } as any);
  await pq.load();
  const q = pq.createQuery(); q.where = "1=1"; q.outFields = ["*"]; q.returnGeometry = true;
  const { features } = await pq.queryFeatures(q);
  const capa = new FeatureLayer({
    source: features,
    fields: pq.fields,
    objectIdField: pq.objectIdField,
    geometryType: "polygon",
    spatialReference: new SpatialReference({ wkid: 4326 }),
    renderer,
    popupTemplate: popupRico(),
    title: "Balotaje 2026",
  } as any);
  await capa.load();
  console.info(`[municipios] GeoParquet (R2) vía ParquetLayer · ${features.length} features · render FeatureLayer`);
  return capa;
}

// Capa de PUESTOS de votación — estilo FIREFLY (John Nelson / Esri): núcleo cálido brillante +
// glow radial vía el efecto `bloom` de la capa. Sobre el basemap oscuro los puntos sueltos
// resplandecen y, donde se agrupan (ciudades), los halos se SUMAN y la zona se enciende sola —
// el mensaje "el voto se concentra en las ciudades" sin clustering (referencia: adventuresinmapping.com).
// Color cálido (apolítico, auditoría E3) que pega con la paleta crema del proyecto.
export function crearPuestos() {
  // TU7 · el bloom es un post-proceso WebGL de pantalla completa: con 13.485 puntos translúcidos es
  // lo más caro en GPU integrada/móvil. En móvil bajamos su intensidad y radio (menos fill-rate) sin
  // clusterizar (el dato crudo ES el mensaje de esta vista). En desktop se conserva el firefly pleno.
  const movil = window.matchMedia("(max-width: 640px)").matches;
  return new GeoJSONLayer({
    url: DATA.puestos,
    title: "Puestos de votación 2026",
    // bloom moderado + núcleo translúcido: en zonas densas (Andes/Caribe) el apilamiento no se
    // quema a blanco sólido; conserva gradiente y estructura. Sin outline (sumaba saturación).
    effect: (movil ? "bloom(0.45, 0.2px, 0.4)" : "bloom(0.7, 0.35px, 0.25)") as any,
    renderer: {
      type: "simple",
      symbol: { type: "simple-marker", style: "circle", color: [255, 216, 130, 0.42],
        outline: null },
      visualVariables: [{ type: "size", field: "censo",
        legendOptions: { title: "Censo electoral del puesto" },
        stops: [{ value: 100, size: 1.4 }, { value: 5000, size: 3.6 }, { value: 30000, size: 8 }] }],
    } as any,
    popupTemplate: {
      title: "{puesto}",
      content: "{mun} · censo {censo}",
      fieldInfos: [{ fieldName: "censo", format: { digitSeparator: true, places: 0 } }],
    } as any,
  });
}

// Límites DEPARTAMENTALES (solo contorno): ancla regional sobre el mosaico municipal (A1).
// Generados por web_data.py disolviendo los municipios del parquet.
export function crearDepartamentos() {
  return new GeoJSONLayer({
    url: DATA.departamentos,
    title: "Departamentos",
    legendEnabled: false,
    popupEnabled: false,
    listMode: "hide" as any,
    renderer: {
      type: "simple",
      symbol: { type: "simple-fill", color: [0, 0, 0, 0],
        outline: { color: [243, 239, 231, 0.18], width: 1 } },
    } as any,
  });
}

// Oculta las etiquetas del basemap que se dibujan SOBRE los datos y/o están en inglés
// (rótulo del país, golfos/mares), conservando las de ciudades que sí funcionan (A3).
// Defensivo: si la estructura del estilo cambia, no rompe nada.
export function limpiarEtiquetasBasemap(view: any) {
  try {
    const refs = view?.map?.basemap?.referenceLayers;
    refs?.forEach?.((ref: any) => {
      ref?.when?.(() => {
        try {
          const capas = ref.currentStyleInfo?.style?.layers || [];
          capas.forEach((l: any) => {
            if (/admin0|marine|bathymetry|disputed|continent|ocean|sea|gulf|bay/i.test(l.id)) {
              try { ref.setStyleLayerVisibility(l.id, false); } catch { /* estilo sin esa capa */ }
            }
          });
        } catch { /* sin estilo legible */ }
      });
    });
  } catch { /* sin reference layers */ }
}
