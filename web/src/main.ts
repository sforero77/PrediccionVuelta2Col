import "./config";   // PRIMERO: fija esriConfig.assetsPath antes de que el SDK cargue workers
import "@arcgis/map-components/dist/components/arcgis-map";
import "@arcgis/map-components/dist/components/arcgis-legend";
import "@arcgis/map-components/dist/components/arcgis-search";
import "@arcgis/map-components/dist/components/arcgis-zoom";
import "@arcgis/map-components/dist/components/arcgis-home";
import FeatureEffect from "@arcgis/core/layers/support/FeatureEffect.js";
import FeatureFilter from "@arcgis/core/layers/support/FeatureFilter.js";
import { setLocale } from "@arcgis/core/intl.js";
import { watch } from "@arcgis/core/core/reactiveUtils.js";
import { crearCapaMunicipios, crearPuestos, crearDepartamentos, limpiarEtiquetasBasemap,
         rPronostico, rClusters, rAbstencion } from "./capa";
import { DATA } from "./config";

setLocale("es");   // tooltips del SDK y separador de miles en español (es-CO)

let capa: any;     // FeatureLayer de municipios (desde ParquetLayer R2); se crea async en start()
const puestos = crearPuestos();
const deptos = crearDepartamentos();   // contornos departamentales (jerarquía cartográfica A1)

const VISTAS = [
  { t: "¿Quién gana?", d: "Quién va arriba en cada municipio", r: rPronostico, puntos: false,
    lee: "Rojo = De la Espriella, azul = Cepeda. El beige central es zona de empate. Toca un municipio para ver su voto de 1ª vuelta y su margen." },
  { t: "Geografía política", d: "Grupos de municipios con voto parecido", r: rClusters, puntos: false,
    lee: "Regiones que dibujaron los propios datos: Pacífico y sur, bastión de Cepeda; interior andino, de De la Espriella. El voto de los perdedores se reparte distinto según la región." },
  { t: "Abstención", d: "Qué tanta gente no votó, municipio a municipio", r: rAbstencion, puntos: false,
    lee: "Solo un retrato de quién no votó; no entra en el pronóstico de quién gana. A nivel nacional ronda el 42%. Pesa en el resultado solo si un bando moviliza más que el otro entre las dos vueltas, y se concentra mucho por regiones." },
  { t: "Puestos de votación", d: "13.485 puntos · entre más grande, más votantes", r: null, puntos: true,
    lee: "El dato más crudo: cada puesto de votación con su censo (cerca de 40 millones). Todo se cuenta mesa a mesa. Toca un punto para ver su nombre y su censo." },
];

let vistaActiva = 0;   // el toggle de empates solo aplica en "¿Quién gana?" (vista 0)

function montarPanel() {
  const cont = document.getElementById("views")!;
  const lee = document.getElementById("comoselee")!;
  const empwrap = document.getElementById("empwrap")!;
  VISTAS.forEach((v, i) => {
    const b = document.createElement("button");
    b.className = "vbtn" + (i === 0 ? " on" : "");
    // A4 · grupo radio accesible: el lector anuncia rol + cuál vista está activa (WCAG 4.1.2)
    b.setAttribute("role", "radio");
    b.setAttribute("aria-checked", i === 0 ? "true" : "false");
    b.innerHTML = `<div class="t">${v.t}</div><div class="d">${v.d}</div>`;
    b.onclick = () => {
      vistaActiva = i;
      if (v.puntos) { puestos.visible = true; capa.visible = false; }
      else { puestos.visible = false; capa.visible = true; capa.renderer = v.r as any; }
      capa.title = v.t;                                   // título de la leyenda dinámico por vista
      empwrap.style.display = i === 0 ? "flex" : "none";  // el toggle solo aplica en ¿Quién gana?
      aplicarEmpates();
      document.querySelectorAll(".vbtn").forEach((x) => { x.classList.remove("on"); x.setAttribute("aria-checked", "false"); });
      b.classList.add("on"); b.setAttribute("aria-checked", "true");
      lee.innerHTML = `<b>Cómo se lee:</b> ${v.lee}`;
      if (esMovil()) sincronizarGaveta(false);   // cerrar la gaveta para ver el mapa (re-aplica inert/aria/ctrls)
    };
    cont.appendChild(b);
  });
  capa.title = VISTAS[0].t;
  lee.innerHTML = `<b>Cómo se lee:</b> ${VISTAS[0].lee}`;
}

type Resumen = { punto: number; lo: number; hi: number; p_victoria: number; n_balotajes: number };
// En el celular la gaveta arranca cerrada: su asa dice ya el veredicto para que no haya que abrirla
// para saber lo principal.
let etiquetaCerrada = "Ver veredicto y mapas";
const RESUMEN_FALLBACK: Resumen = { punto: 50.2, lo: 29, hi: 72, p_victoria: 51, n_balotajes: 4 };

// Lee resumen.json (derivado del parquet CV) y puebla las cifras del veredicto. Si falla, deja
// los valores horneados en el HTML. Devuelve el resumen para usarlo en el resumen nacional.
async function cargarResumen(): Promise<Resumen> {
  try {
    const r = (await fetch(DATA.resumen).then((x) => x.json())) as Resumen;
    const set = (id: string, v: any) => { const e = document.getElementById(id); if (e) e.textContent = String(v); };
    set("v-pwin", r.p_victoria); set("v-pcep", 100 - r.p_victoria);   // ambas probabilidades (U2/U3)
    etiquetaCerrada = `Pronóstico: ${r.p_victoria}/${100 - r.p_victoria}, un volado · ver por qué`;
    const lab = document.getElementById("sheet-label");
    if (lab && !document.getElementById("panel")?.classList.contains("abierto")) lab.textContent = etiquetaCerrada;
    set("v-lo", Math.round(r.lo)); set("v-hi", Math.round(r.hi)); set("v-n", r.n_balotajes); set("v-n2", r.n_balotajes);
    // marcador del valor en el gauge (Espriella a la IZQUIERDA → left = 100 - punto)
    const left = `${(100 - r.punto).toFixed(1)}%`;
    const pt = document.getElementById("v-pt"), lbl = document.getElementById("v-ptlbl");
    if (pt) pt.style.left = left;
    if (lbl) { lbl.style.left = left; lbl.textContent = `${r.punto}%`; }
    // banda 95% sobre el gauge: span [100-hi, 100-lo] (mismo eje invertido que el marcador)
    const band = document.getElementById("g-band");
    if (band) { band.style.left = `${100 - r.hi}%`; band.style.width = `${r.hi - r.lo}%`; }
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
      `De la Espriella lidera en <b style="color:var(--ink)">${esp}</b> de ${total} municipios. ` +
      `<span style="color:var(--ink-faint)">Pero ganar municipios no es ganar votos: el voto se concentra en las ciudades.</span><br>` +
      `A nivel nacional saca <b style="color:var(--ink)">${r.punto}%</b> (el valor central del pronóstico), ` +
      `<span style="color:var(--ink-faint)">con un rango posible de [${lo}%, ${hi}%] y una probabilidad de ganar de ≈50/50: un volado con ${r.n_balotajes} casos parecidos.</span>`;
  } catch { el.textContent = "—"; }
}

// Aplica (o limpia) el resaltado de empates según el checkbox. Solo tiene sentido en la vista
// "¿Quién gana?" (vista 0); en las demás se limpia. La leyenda refleja el estado del toggle.
function aplicarEmpates() {
  const chk = document.getElementById("empates") as HTMLInputElement | null;
  const activo = vistaActiva === 0 && !!chk?.checked;
  capa.featureEffect = activo
    ? new FeatureEffect({
        filter: new FeatureFilter({ where: "pred_esp_r2 >= 48 AND pred_esp_r2 <= 52" }),
        // bloom moderado: el resaltado conserva el BEIGE de la leyenda (1.4 lo quemaba a blanco,
        // un símbolo que no existía en ninguna leyenda — auditoría B3)
        includedEffect: "bloom(0.8, 0.4px, 0.05) drop-shadow(0, 0, 3px)",
        excludedEffect: "opacity(28%) grayscale(70%)",
      })
    : (null as any);
  const ti = document.getElementById("leyti");
  if (ti) ti.textContent = activo ? "Leyenda · empates resaltados (48–52%)" : "Leyenda";
}

function empatesToggle() {
  const chk = document.getElementById("empates") as HTMLInputElement;
  chk.addEventListener("change", aplicarEmpates);
}

function buscador() {
  const s = document.getElementById("buscar") as any;
  if (!s) return;
  const aplicar = () => {
    s.includeDefaultSources = false;   // sin geocoder global: el caso de uso es "busca tu municipio"
    s.sources = [{ layer: capa, searchFields: ["mun_nombre", "dep_nombre"], displayField: "mun_nombre",
      suggestionTemplate: "{mun_nombre}, {dep_nombre}",   // distingue homónimos en el desplegable
      name: "Municipios", placeholder: "Busca tu municipio…", exactMatch: false, outFields: ["*"] }];
  };
  aplicar();
  // re-aplicar cuando el componente termina de inicializar (si no, el widget interno puede
  // pisar las props y mostrar el geocoder genérico "Buscar dirección o lugar")
  s.addEventListener?.("arcgisReady", aplicar, { once: true });
}

// Feedback inmediato al pasar sobre un municipio: cursor pointer + HIGHLIGHT del polígono
// (outline claro vía layerView.highlight; auditoría B2). hitTest con throttle suave.
function hoverPointer() {
  const view = mapEl.view;
  if (!view) return;
  view.highlightOptions = { color: "#f3efe7", haloOpacity: 0.85, fillOpacity: 0.06 } as any;
  // En MÓVIL no hay hover: el listener pointer-move dispara con el toque y resalta el municipio ANTES
  // del popup (se siente como "agarrar/seleccionar" el mapa, y el tap parece de dos pasos). El tap
  // ya abre el popup por sí solo, así que en móvil no enganchamos el resaltado de hover.
  if (esMovil()) return;
  const HOVER_THROTTLE_MS = 120;   // AR9 · no recalcular el hitTest en cada pixel
  let ultimo = 0, lv: any = null, marca: any = null;
  view.whenLayerView(capa).then((x: any) => { lv = x; }).catch(() => {});
  view.on("pointer-move", (ev: any) => {
    const ahora = Date.now();
    if (ahora - ultimo < HOVER_THROTTLE_MS) return;
    ultimo = ahora;
    view.hitTest(ev, { include: [capa, puestos] }).then((h: any) => {
      view.container.style.cursor = h.results?.length ? "pointer" : "default";
      const g = h.results?.find((r: any) => r.graphic?.layer === capa)?.graphic;
      marca?.remove(); marca = g && lv ? lv.highlight(g) : null;
    }).catch(() => {});
  });
}

// Indicador "Dibujando el mapa…" mientras alguna capa repinta (los cambios de modo tardan 2–3s
// sin feedback; auditoría A6/4.6). Observa layerView.updating de coroplético y puestos.
function indicadorPintado() {
  const el = document.getElementById("pintando");
  const view = mapEl.view;
  if (!el || !view) return;
  const est = { a: false, b: false };
  const pinta = () => { el.style.display = est.a || est.b ? "block" : "none"; };
  view.whenLayerView(capa).then((lv: any) => watch(() => lv.updating, (u: boolean) => { est.a = u; pinta(); })).catch(() => {});
  view.whenLayerView(puestos).then((lv: any) => watch(() => lv.updating, (u: boolean) => { est.b = u; pinta(); })).catch(() => {});
}

const esMovil = () => window.matchMedia("(max-width: 640px)").matches;

// Estado único de la gaveta móvil: abre/cierra el panel y SINCRONIZA todo lo dependiente — clase en
// body (el CSS oculta la barra de controles que flotaba encima), aria-expanded, el texto del handle
// e `inert` del contenido (A8). Lo invocan el handle, el cambio de vista y el cambio de breakpoint,
// para que el estado nunca quede inconsistente.
function sincronizarGaveta(abierto: boolean) {
  const panel = document.getElementById("panel");
  if (!panel) return;
  panel.classList.toggle("abierto", abierto);
  document.body.classList.toggle("gaveta-abierta", abierto);
  document.getElementById("sheet-handle")?.setAttribute("aria-expanded", String(abierto));   // V3
  const label = document.getElementById("sheet-label");
  if (label) label.textContent = abierto ? "Cerrar" : etiquetaCerrada;
  // inert solo cuando está CERRADA y en móvil (el contenido queda fuera de pantalla); abierta o
  // desktop → interactivo. Va sobre el wrapper de scroll (todo el contenido salvo el handle).
  document.getElementById("sheet-scroll")?.toggleAttribute("inert", !abierto && esMovil());
}

// Móvil: el panel es una GAVETA (peek + tap para abrir) y la leyenda un chip colapsable.
// En desktop estos elementos no hacen nada (handle oculto por CSS; toggle no colapsa).
function configurarMovil() {
  const panel = document.getElementById("panel");
  const ley = document.getElementById("leyenda");
  const leyToggle = document.getElementById("ley-toggle");
  document.getElementById("sheet-handle")?.addEventListener("click",
    () => sincronizarGaveta(!panel?.classList.contains("abierto")));
  leyToggle?.addEventListener("click", () => { if (esMovil()) ley?.classList.toggle("colapsada"); });
  if (esMovil()) { ley?.classList.add("colapsada"); sincronizarGaveta(false); }   // gaveta y leyenda plegadas
  else { leyToggle?.setAttribute("tabindex", "-1"); }   // A6 · en desktop el toggle no hace nada → no es tab-stop
  // re-sincronizar al cruzar el breakpoint (rotación/resize): evita estado inconsistente (inert, clases)
  window.matchMedia("(max-width: 640px)").addEventListener("change", (e) => {
    if (e.matches) { ley?.classList.add("colapsada"); sincronizarGaveta(panel?.classList.contains("abierto") ?? false); }
    else { ley?.classList.remove("colapsada"); sincronizarGaveta(false); }
  });
}

const TIMEOUT_CARGA_MS = 15000;   // AR9 · red de seguridad: nunca dejar el overlay pegado
const mapEl = document.querySelector("arcgis-map") as any;
const ocultarLoading = () => document.getElementById("loading")?.classList.add("oculto");
// U10 · si el parquet/WASM/R2 falla, no dejar un "mapa en blanco mudo": convertir el overlay en
// un estado de error con reintento (la ruta de datos R2 es real y puede caer el día de la elección).
const mostrarErrorCarga = () => {
  const o = document.getElementById("loading");
  if (!o) return;
  o.classList.remove("oculto");
  o.innerHTML =
    '<div style="text-align:center;max-width:280px;line-height:1.5;text-transform:none;letter-spacing:0">' +
    'No pudimos cargar el mapa.<br><span style="font-size:11px">Revisa tu conexión e inténtalo de nuevo.</span>' +
    '<br><button id="reintentar" style="margin-top:14px;background:var(--ink);color:var(--bg);border:none;' +
    'border-radius:8px;padding:9px 16px;font:inherit;cursor:pointer">Reintentar</button></div>';
  document.getElementById("reintentar")?.addEventListener("click", () => location.reload());
};
setTimeout(ocultarLoading, TIMEOUT_CARGA_MS);

async function start() {
  const m = mapEl.map ?? mapEl.view?.map;
  try {
    capa = await crearCapaMunicipios(rPronostico);     // ParquetLayer (R2) → FeatureLayer cliente
    m.add(capa); m.add(deptos); m.add(puestos); puestos.visible = false;   // deptos sobre el coroplético
    // ocultar "Cargando…" cuando la capa hace su primer paint (ya bajó parquet + WASM)
    mapEl.view?.whenLayerView(capa).then(ocultarLoading).catch(mostrarErrorCarga);
  } catch (e) {
    console.error("[main] no se pudo montar la capa de municipios:", e);
    mostrarErrorCarga();
  }
  if (mapEl.view?.ui) mapEl.view.ui.components = [];   // limpiar UI por defecto (zoom oculto tras el panel)
  limpiarEtiquetasBasemap(mapEl.view);                 // sin rótulo de país/mares sobre los datos (A3)
  montarPanel(); buscador(); empatesToggle(); hoverPointer(); indicadorPintado(); configurarMovil();
  if (capa) cargarResumen().then((r) => capa.when(() => resumen(r)));
}
if (mapEl.ready) start();
else mapEl.addEventListener("arcgisViewReadyChange", () => mapEl.ready && start(), { once: true });
