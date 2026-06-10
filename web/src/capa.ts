// Capa GeoJSON + renderers compartidos (explorador y scrollytelling)
import GeoJSONLayer from "@arcgis/core/layers/GeoJSONLayer.js";
import ClassBreaksRenderer from "@arcgis/core/renderers/ClassBreaksRenderer.js";
import UniqueValueRenderer from "@arcgis/core/renderers/UniqueValueRenderer.js";
import SimpleFillSymbol from "@arcgis/core/symbols/SimpleFillSymbol.js";
import SimpleLineSymbol from "@arcgis/core/symbols/SimpleLineSymbol.js";
import { popupRico } from "./popup";
import { DIVERG } from "./paleta";   // escala divergente centrada en 50% (fuente única)

const linea = new SimpleLineSymbol({ color: [13, 12, 11, 0.5], width: 0.3 });
export const fill = (c: number[]) => new SimpleFillSymbol({ color: c, outline: linea });

export const rPronostico = new ClassBreaksRenderer({
  field: "pred_esp_r2",
  // sin defaultSymbol: los cortes 0–100 cubren todo el rango; evita la clase "others" vacía en la leyenda
  classBreakInfos: [
    { minValue: 0, maxValue: 42, symbol: fill([...DIVERG.izqFuerte, 0.9]), label: "Cepeda fuerte (<42%)" },
    { minValue: 42, maxValue: 48, symbol: fill([...DIVERG.izqMedio, 0.85]), label: "Cepeda (42–48%)" },
    { minValue: 48, maxValue: 52, symbol: fill([...DIVERG.empate, 0.7]), label: "Empate (48–52%)" },
    { minValue: 52, maxValue: 58, symbol: fill([...DIVERG.derMedio, 0.85]), label: "De la Espriella (52–58%)" },
    { minValue: 58, maxValue: 100, symbol: fill([...DIVERG.derFuerte, 0.9]), label: "De la Espriella fuerte (>58%)" },
  ],
});

export const rClusters = new UniqueValueRenderer({
  field: "cluster_label",
  defaultSymbol: fill([90, 90, 90, 0.6]),
  uniqueValueInfos: [
    { value: "Bastion Cepeda (izq)", symbol: fill([33, 102, 172, 0.9]), label: "Bastión Cepeda" },
    { value: "Competido leve-izq", symbol: fill([146, 197, 222, 0.85]), label: "Competido (leve izq.)" },
    { value: "Derecha+centro", symbol: fill([239, 138, 98, 0.85]), label: "Derecha + centro" },
    { value: "Bastion Espriella (der)", symbol: fill([178, 24, 43, 0.9]), label: "Bastión De la Espriella" },
    { value: "Derecha-eliminada", symbol: fill([123, 50, 148, 0.8]), label: "Derecha eliminada" },
  ],
});

export const rR1 = new ClassBreaksRenderer({
  field: "esp_r1",
  defaultSymbol: fill([120, 120, 120, 0.6]),
  classBreakInfos: [
    { minValue: 0, maxValue: 30, symbol: fill([33, 102, 172, 0.9]), label: "Cepeda fuerte" },
    { minValue: 30, maxValue: 45, symbol: fill([146, 197, 222, 0.8]), label: "Cepeda" },
    { minValue: 45, maxValue: 55, symbol: fill([237, 233, 224, 0.7]), label: "Parejo" },
    { minValue: 55, maxValue: 70, symbol: fill([239, 138, 98, 0.85]), label: "De la Espriella" },
    { minValue: 70, maxValue: 100, symbol: fill([178, 24, 43, 0.9]), label: "De la Espriella fuerte" },
  ],
});

export const rAbstencion = new ClassBreaksRenderer({
  field: "abstencion_pct",
  defaultSymbol: fill([120, 120, 120, 0.6]),
  classBreakInfos: [
    { minValue: 0, maxValue: 35, symbol: fill([255, 245, 196, 0.85]), label: "< 35%" },
    { minValue: 35, maxValue: 45, symbol: fill([254, 196, 79, 0.85]), label: "35–45%" },
    { minValue: 45, maxValue: 55, symbol: fill([217, 130, 32, 0.85]), label: "45–55%" },
    { minValue: 55, maxValue: 65, symbol: fill([153, 80, 20, 0.88]), label: "55–65%" },
    { minValue: 65, maxValue: 100, symbol: fill([102, 47, 12, 0.9]), label: "> 65%" },
  ],
});

export function crearCapa(renderer: any = rPronostico) {
  return new GeoJSONLayer({
    url: "data/pronostico_2026.geojson",
    title: "Balotaje 2026",
    renderer,
    popupTemplate: popupRico(),
  });
}

// Capa de PUESTOS de votación (puntos con censo) — muestra el dato crudo recolectado
export function crearPuestos() {
  return new GeoJSONLayer({
    url: "data/puestos_2026.geojson",
    title: "Puestos de votación 2026",
    renderer: {
      type: "simple",
      symbol: { type: "simple-marker", style: "circle", color: [243, 239, 231, 0.55],
        outline: { color: [13, 12, 11, 0.3], width: 0.2 } },
      visualVariables: [{ type: "size", field: "censo",
        stops: [{ value: 100, size: 2 }, { value: 5000, size: 5 }, { value: 30000, size: 11 }] }],
    } as any,
    popupTemplate: {
      title: "{puesto}",
      content: "{mun} · censo {censo}",
      fieldInfos: [{ fieldName: "censo", format: { digitSeparator: true, places: 0 } }],
    } as any,
  });
}
