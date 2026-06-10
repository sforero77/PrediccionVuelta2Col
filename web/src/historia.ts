import "@arcgis/map-components/dist/components/arcgis-map";
import { setLocale } from "@arcgis/core/intl.js";
import { crearCapa, crearPuestos, rPronostico, rClusters, rR1 } from "./capa";

setLocale("es");

const RENDERERS: Record<string, any> = { r1: rR1, pron: rPronostico, geo: rClusters };
const capa = crearCapa(rR1);
const puestos = crearPuestos();

const mapEl = document.querySelector("arcgis-map") as any;
document.getElementById("mapwrap")!.style.pointerEvents = "none";

function start() {
  const m = mapEl.map ?? mapEl.view?.map;
  m.add(capa);
  m.add(puestos);
  puestos.visible = false;
  observar();
}
if (mapEl.ready) start();
else mapEl.addEventListener("arcgisViewReadyChange", () => mapEl.ready && start(), { once: true });

// --- render de matrices de transferencia (barras divididas rojo/azul) ---
const ROWLAB = ["Finalista DER", "Finalista IZQ", "Elim. derecha", "Centro (Fajardo)", "Otros"];
function renderMtx(id: string, mat: number[][]) {
  const el = document.getElementById(id);
  if (!el || !mat) return;
  el.innerHTML =
    `<div class="h"><span>Bloque 1ª vuelta</span><span>→ a quién va</span></div>` +
    mat.map((r, i) => {
      const [esp, cep] = r;
      return `<div class="mrow"><span class="ml">${ROWLAB[i]}</span><span class="mbar">` +
        `<span class="mr" style="width:${esp}%">${esp > 13 ? esp + "%" : ""}</span>` +
        `<span class="mi" style="width:${cep}%">${cep > 13 ? cep + "%" : ""}</span></span></div>`;
    }).join("");
}
fetch("data/matrices.json").then((r) => r.json()).then((d) => {
  renderMtx("mtx-nacional", d.nacional);
  renderMtx("mtx-izq", d.cluster_izq);
  renderMtx("mtx-der", d.cluster_der);
}).catch(() => {});

// cifras nacionales desde resumen.json (derivado del parquet CV); fallback = valores en el HTML
fetch("data/resumen.json").then((r) => r.json()).then((r) => {
  const set = (id: string, v: any) => { const e = document.getElementById(id); if (e) e.textContent = String(v); };
  set("h-punto", r.punto); set("h-pwin", r.p_victoria); set("h-pcep", 100 - r.p_victoria);
  set("h-lo", Math.round(r.lo)); set("h-hi", Math.round(r.hi));
  set("h-lo2", Math.round(r.lo)); set("h-hi2", Math.round(r.hi));
}).catch(() => {});

// --- scrollytelling: cada paso cambia la vista del mapa ---
function observar() {
  const steps = Array.from(document.querySelectorAll<HTMLElement>(".step"));
  let actual = "";
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting && e.intersectionRatio > 0.5) {
        steps.forEach((s) => s.classList.remove("active"));
        const step = e.target as HTMLElement;
        step.classList.add("active");
        const v = step.dataset.view || "pron";
        if (v !== actual) {
          actual = v;
          if (v === "puestos") {
            puestos.visible = true; capa.visible = false;
          } else {
            puestos.visible = false; capa.visible = true;
            capa.renderer = RENDERERS[v] as any;
          }
        }
      }
    });
  }, { threshold: [0.5, 0.7] });
  steps.forEach((s) => io.observe(s));
}

// --- barra de progreso ---
const prog = document.getElementById("progress")!;
addEventListener("scroll", () => {
  const h = document.documentElement;
  prog.style.width = (h.scrollTop / (h.scrollHeight - h.clientHeight) * 100) + "%";
}, { passive: true });
