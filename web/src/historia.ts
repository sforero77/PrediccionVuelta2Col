import "./config";   // PRIMERO: esriConfig.assetsPath antes de que el SDK cargue workers
import "@arcgis/map-components/dist/components/arcgis-map";
import { setLocale } from "@arcgis/core/intl.js";
import { crearCapaMunicipios, crearPuestos, crearDepartamentos, limpiarEtiquetasBasemap,
         rPronostico, rClusters, rR1 } from "./capa";
import { DATA } from "./config";

setLocale("es");

const RENDERERS: Record<string, any> = { r1: rR1, pron: rPronostico, geo: rClusters };
let capa: any;     // FeatureLayer (ParquetLayer R2); async en start()
const puestos = crearPuestos();
const deptos = crearDepartamentos();

const mapEl = document.querySelector("arcgis-map") as any;
document.getElementById("mapwrap")!.style.pointerEvents = "none";

async function start() {
  const m = mapEl.map ?? mapEl.view?.map;
  try {
    capa = await crearCapaMunicipios(rR1);
    m.add(capa);
    m.add(deptos);
    m.add(puestos);
    puestos.visible = false;
    limpiarEtiquetasBasemap(mapEl.view);
  } catch (e) {
    // AR1 · si R2/WASM/parquet falla, el mapa de fondo (decorativo) no monta, pero el relato y el
    // scrollytelling deben seguir. No dejamos una promesa rechazada sin manejar.
    console.error("[historia] mapa de fondo no disponible (el relato sigue funcionando):", e);
  }
  observar();   // siempre: los dots y los cambios de paso no dependen de que el mapa cargue
}
if (mapEl.ready) start();
else mapEl.addEventListener("arcgisViewReadyChange", () => mapEl.ready && start(), { once: true });

// --- render de matrices de transferencia (barras divididas rojo/azul) ---
const ROWLAB = ["Finalista DER", "Finalista IZQ", "Elim. derecha", "Centro (Fajardo)", "Otros"];
function renderMtx(id: string, mat: number[][]) {
  const el = document.getElementById(id);
  if (!el || !mat) return;
  el.innerHTML =
    `<div class="h"><span>Bloque 1ª vuelta</span><span>→ <b style="color:var(--der)">Espriella</b> · <b style="color:var(--izq)">Cepeda</b></span></div>` +
    mat.map((r, i) => {
      const [esp, cep] = r;
      const hl = ROWLAB[i].includes("Fajardo") ? " hl" : "";   // la fila que el paso 06 pide mirar
      return `<div class="mrow${hl}"><span class="ml">${ROWLAB[i]}</span><span class="mbar">` +
        `<span class="mr" style="width:${esp}%">${esp > 13 ? esp + "%" : ""}</span>` +
        `<span class="mi" style="width:${cep}%">${cep > 13 ? cep + "%" : ""}</span></span></div>`;
    }).join("");
}
fetch(DATA.matrices).then((r) => r.json()).then((d) => {
  renderMtx("mtx-nacional", d.nacional);
  renderMtx("mtx-izq", d.cluster_izq);
  renderMtx("mtx-der", d.cluster_der);
}).catch(() => {});

// cifras nacionales desde resumen.json (derivado del parquet CV); fallback = valores en el HTML
fetch(DATA.resumen).then((r) => r.json()).then((r) => {
  const set = (id: string, v: any) => { const e = document.getElementById(id); if (e) e.textContent = String(v); };
  set("h-punto", r.punto); set("h-pwin", r.p_victoria); set("h-pcep", 100 - r.p_victoria);
  set("h-lo", Math.round(r.lo)); set("h-hi", Math.round(r.hi));
  set("h-lo2", Math.round(r.lo)); set("h-hi2", Math.round(r.hi));
}).catch(() => {});

// --- scrollytelling: cada paso cambia la vista del mapa ---
function observar() {
  const steps = Array.from(document.querySelectorAll<HTMLElement>(".step"));
  // indicador fijo de pasos (dots): orienta y evita la sensación de "página rota"
  const dc = document.createElement("div"); dc.id = "dots";
  dc.setAttribute("role", "navigation"); dc.setAttribute("aria-label", "Pasos del relato");
  // U6 · dots navegables: botones con salto al paso + etiqueta (antes <span> pasivos sin teclado)
  const dots = steps.map((s, i) => {
    const d = document.createElement("button"); d.className = "dot"; d.type = "button";
    d.setAttribute("aria-label", `Ir al paso ${i + 1}`);
    d.addEventListener("click", () => s.scrollIntoView({ behavior: "smooth", block: "center" }));
    dc.appendChild(d); return d;
  });
  document.body.appendChild(dc);
  let actual = "";
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting && e.intersectionRatio > 0.5) {
        steps.forEach((s) => s.classList.remove("active"));
        const step = e.target as HTMLElement;
        step.classList.add("active");
        dots.forEach((d, i) => d.classList.toggle("on", steps[i] === step));
        const v = step.dataset.view || "pron";
        if (v !== actual) {
          actual = v;
          if (v === "puestos") {
            puestos.visible = true; if (capa) capa.visible = false;
          } else {
            puestos.visible = false;
            if (capa) { capa.visible = true; capa.renderer = RENDERERS[v] as any; }   // guard: mapa puede no haber montado (AR1)
          }
        }
      }
    });
  }, { threshold: [0.5, 0.7] });
  steps.forEach((s) => io.observe(s));
}

// --- fondo oscuro en el primer (hero) y último tramo (veredicto + footer) ---
// El mapa es decorativo en el medio del relato; en la entrada y el cierre estorba la lectura, así que
// encendemos un panel oscuro sólido cuando alguno de esos tramos (.dark-zone) está mayormente visible.
const darkbg = document.getElementById("darkbg");
const zonasOscuras = new Set<Element>();
const obsOscuro = new IntersectionObserver((entries) => {
  entries.forEach((e) => {
    if (e.intersectionRatio >= 0.45) zonasOscuras.add(e.target);
    else zonasOscuras.delete(e.target);
  });
  if (darkbg) darkbg.style.opacity = zonasOscuras.size ? "1" : "0";
}, { threshold: [0, 0.45, 1] });
document.querySelectorAll(".dark-zone").forEach((z) => obsOscuro.observe(z));

// --- barra de progreso ---
const prog = document.getElementById("progress")!;
addEventListener("scroll", () => {
  const h = document.documentElement;
  prog.style.width = (h.scrollTop / (h.scrollHeight - h.clientHeight) * 100) + "%";
}, { passive: true });
