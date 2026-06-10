import "@arcgis/map-components/dist/components/arcgis-map";
import "@arcgis/map-components/dist/components/arcgis-legend";
import "@arcgis/map-components/dist/components/arcgis-search";
import "@arcgis/map-components/dist/components/arcgis-zoom";
import "@arcgis/map-components/dist/components/arcgis-home";
import FeatureEffect from "@arcgis/core/layers/support/FeatureEffect.js";
import FeatureFilter from "@arcgis/core/layers/support/FeatureFilter.js";
import { setLocale } from "@arcgis/core/intl.js";
import { crearCapa, crearPuestos, rPronostico, rClusters, rAbstencion } from "./capa";

setLocale("es");   // tooltips del SDK y separador de miles en español (es-CO)

const capa = crearCapa(rPronostico);
const puestos = crearPuestos();

const VISTAS = [
  { t: "¿Quién gana?", d: "Cuota predicha de De la Espriella (divergente en 50%)", r: rPronostico, puntos: false,
    lee: "Rojo = De la Espriella, azul = Cepeda. El gris central es zona de empate. Haz clic en un municipio para ver su gráfica de 1ª vuelta y rango de confianza." },
  { t: "Geografía política", d: "Clusters por perfil de 1ª vuelta (data-driven)", r: rClusters, puntos: false,
    lee: "Regiones aprendidas de los datos: Pacífico/sur = bastión Cepeda, interior andino = bastión De la Espriella. La transferencia difiere por contexto." },
  { t: "Abstención", d: "% de abstención por municipio (legitimidad)", r: rAbstencion, puntos: false,
    lee: "Salida descriptiva de participación, separada del pronóstico. La abstención (~42% nacional, ponderada por censo) no compite por el triunfo — solo influye por movilización diferencial entre rondas; está fuertemente agrupada en el espacio." },
  { t: "Puestos de votación", d: "13.485 puntos · tamaño = censo electoral", r: null, puntos: true,
    lee: "El dato crudo recolectado: cada puesto de votación con su censo (~40M). Todo se cuenta mesa a mesa. Clic en un punto para su nombre y censo." },
];

function montarPanel() {
  const cont = document.getElementById("views")!;
  const lee = document.getElementById("comoselee")!;
  VISTAS.forEach((v, i) => {
    const b = document.createElement("button");
    b.className = "vbtn" + (i === 0 ? " on" : "");
    b.innerHTML = `<div class="t">${v.t}</div><div class="d">${v.d}</div>`;
    b.onclick = () => {
      if (v.puntos) { puestos.visible = true; capa.visible = false; capa.featureEffect = null as any; }
      else { puestos.visible = false; capa.visible = true; capa.renderer = v.r as any; aplicarEmpates(); }
      document.querySelectorAll(".vbtn").forEach((x) => x.classList.remove("on"));
      b.classList.add("on");
      lee.innerHTML = `<b>Cómo se lee:</b> ${v.lee}`;
    };
    cont.appendChild(b);
  });
  lee.innerHTML = `<b>Cómo se lee:</b> ${VISTAS[0].lee}`;
}

type Resumen = { punto: number; lo: number; hi: number; p_victoria: number; n_balotajes: number };
const RESUMEN_FALLBACK: Resumen = { punto: 50.2, lo: 37, hi: 63, p_victoria: 51, n_balotajes: 4 };

// Lee resumen.json (derivado del parquet CV) y puebla las cifras del veredicto. Si falla, deja
// los valores horneados en el HTML. Devuelve el resumen para usarlo en el resumen nacional.
async function cargarResumen(): Promise<Resumen> {
  try {
    const r = (await fetch("data/resumen.json").then((x) => x.json())) as Resumen;
    const set = (id: string, v: any) => { const e = document.getElementById(id); if (e) e.textContent = String(v); };
    set("v-punto", r.punto); set("v-pwin", r.p_victoria); set("v-pcep", 100 - r.p_victoria);
    set("v-lo", Math.round(r.lo)); set("v-hi", Math.round(r.hi)); set("v-n", r.n_balotajes);
    return r;
  } catch { return RESUMEN_FALLBACK; }
}

async function resumen(r: Resumen) {
  const el = document.getElementById("resumen")!;
  const lo = Math.round(r.lo), hi = Math.round(r.hi);
  try {
    const total = await capa.queryFeatureCount();
    const esp = await capa.queryFeatureCount({ where: "pred_esp_r2 > 50" } as any);
    // NO mostramos el promedio simple de municipios (≈56%): sobrerrepresenta lo rural pro-Espriella.
    // El número nacional es la mediana del pronóstico desplegado (CV, corregido por sesgo).
    el.innerHTML =
      `De la Espriella lidera en <b style="color:var(--ink)">${esp}</b> de ${total} municipios ` +
      `<span style="color:var(--ink-faint)">— pero ganar municipios ≠ ganar votos: el voto se concentra en las ciudades.</span><br>` +
      `Cuota nacional <b style="color:var(--ink)">${r.punto}%</b> (mediana del pronóstico) · ` +
      `<span style="color:var(--ink-faint)">empate técnico — banda 95% [${lo}%, ${hi}%], P(victoria) ${r.p_victoria}%.</span>`;
  } catch { el.textContent = "—"; }
}

// Aplica (o limpia) el resaltado de empates según el checkbox. Reutilizable para que el estado
// quede coherente al cambiar de vista (no se queda un efecto colgado tras pasar por "Puestos").
function aplicarEmpates() {
  const chk = document.getElementById("empates") as HTMLInputElement | null;
  capa.featureEffect = chk?.checked
    ? new FeatureEffect({
        filter: new FeatureFilter({ where: "pred_esp_r2 >= 48 AND pred_esp_r2 <= 52" }),
        includedEffect: "bloom(1.4, 0.5px, 0.1) drop-shadow(0, 0, 3px)",
        excludedEffect: "opacity(28%) grayscale(70%)",
      })
    : (null as any);
}

function empatesToggle() {
  const chk = document.getElementById("empates") as HTMLInputElement;
  chk.addEventListener("change", aplicarEmpates);
}

function buscador() {
  const s = document.getElementById("buscar") as any;
  if (!s) return;
  s.includeDefaultSources = false;
  s.sources = [{ layer: capa, searchFields: ["mun_nombre", "dep_nombre"], displayField: "mun_nombre",
    suggestionTemplate: "{mun_nombre}, {dep_nombre}",   // distingue homónimos en el desplegable
    name: "Municipios", placeholder: "Buscar municipio…", exactMatch: false, outFields: ["*"] }];
}

const mapEl = document.querySelector("arcgis-map") as any;
function start() {
  const m = mapEl.map ?? mapEl.view?.map;
  m.add(capa); m.add(puestos); puestos.visible = false;
  if (mapEl.view?.ui) mapEl.view.ui.components = [];   // limpiar UI por defecto (zoom oculto tras el panel)
  montarPanel(); buscador(); empatesToggle();
  cargarResumen().then((r) => capa.when(() => resumen(r)));
}
if (mapEl.ready) start();
else mapEl.addEventListener("arcgisViewReadyChange", () => mapEl.ready && start(), { once: true });
