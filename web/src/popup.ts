// Popup rico: Arcade (rango de confianza + lectura) + CustomContent (gráfica DOM)
import PopupTemplate from "@arcgis/core/PopupTemplate.js";
import CustomContent from "@arcgis/core/popup/content/CustomContent.js";
import { COLOR as C } from "./paleta";

function el(tag: string, css?: string, text?: string): HTMLElement {
  const e = document.createElement(tag);
  if (css) e.style.cssText = css;
  if (text != null) e.textContent = text;
  return e;
}
function rotulo(t: string) {
  return el("div", "font-family:ui-monospace,monospace;font-size:9.5px;letter-spacing:.08em;text-transform:uppercase;color:#9a948a;margin:12px 0 6px", t);
}
function barra(nombre: string, pct: number, color: string, max: number) {
  const row = el("div", "display:flex;align-items:center;gap:8px;margin:4px 0;font-size:12px");
  const track = el("div", "flex:1;height:11px;background:rgba(140,140,160,.16);border-radius:5px;overflow:hidden");
  track.appendChild(el("div", `height:100%;width:${Math.max(2, (pct / max) * 100)}%;background:${color};border-radius:5px`));
  row.append(
    el("span", `flex:0 0 86px;color:${C.ink};white-space:nowrap;overflow:hidden;text-overflow:ellipsis`, nombre),
    track,
    el("span", "flex:0 0 42px;text-align:right;color:#aeb6c4;font-variant-numeric:tabular-nums", `${pct.toFixed(1)}%`),
  );
  return row;
}

function grafico(a: Record<string, any>): HTMLElement {
  const cont = el("div", "font-family:system-ui,sans-serif;margin:2px 0 6px;min-width:260px");
  // 1ª vuelta
  const r1 = [
    { n: "De la Espriella", p: +a.esp_r1 || 0, c: C.der },
    { n: "Cepeda", p: +a.cep_r1 || 0, c: C.izq },
    { n: "Paloma Valencia", p: +a.paloma_r1 || 0, c: C.paloma },
    { n: "Fajardo", p: +a.fajardo_r1 || 0, c: C.fajardo },
  ].sort((x, y) => y.p - x.p);
  const max = Math.max(...r1.map((x) => x.p), 1);
  cont.append(rotulo("Primera vuelta · % sobre candidatos"));
  r1.forEach((x) => cont.appendChild(barra(x.n, x.p, x.c, max)));

  // pronóstico 2ª vuelta: barra dividida + rango de confianza
  const esp = +a.pred_esp_r2 || 0, cep = +a.pred_cep_r2 || 0;
  const lo = +a.pred_lo || 0, hi = +a.pred_hi || 0;
  // la banda va en el rótulo (visible sin scroll), no solo en la mini-escala de abajo
  cont.append(rotulo(`Pronóstico 2ª vuelta · banda ${lo.toFixed(0)}–${hi.toFixed(0)}%`));
  const split = el("div", "position:relative;height:22px;border-radius:6px;overflow:hidden;display:flex;font-family:ui-monospace,monospace;font-size:10.5px");
  const espR = Math.round(esp), cepR = 100 - espR;   // redondeo complementario: siempre suman 100%
  split.append(
    el("div", `width:${esp}%;background:${C.der};color:#fff;display:flex;align-items:center;padding-left:6px;white-space:nowrap;overflow:hidden`, `Espriella ${espR}%`),
    el("div", `width:${cep}%;background:${C.izq};color:#fff;display:flex;align-items:center;justify-content:flex-end;padding-right:6px;white-space:nowrap;overflow:hidden`, `${cepR}% Cepeda`),
  );
  cont.appendChild(split);
  // banda de confianza (lo–hi) bajo la barra
  const bandWrap = el("div", "position:relative;height:16px;margin-top:3px");
  bandWrap.appendChild(el("div", `position:absolute;left:${lo}%;width:${Math.max(1, hi - lo)}%;top:6px;height:4px;background:rgba(243,239,231,.5);border-radius:2px`));
  bandWrap.appendChild(el("div", "position:absolute;left:50%;top:2px;width:1px;height:12px;background:#888"));
  bandWrap.appendChild(el("div", `position:absolute;left:${lo}%;top:0;font-size:9px;color:#9a948a;transform:translateX(-50%)`, `${lo.toFixed(0)}`));
  bandWrap.appendChild(el("div", `position:absolute;left:${hi}%;top:0;font-size:9px;color:#9a948a;transform:translateX(-50%)`, `${hi.toFixed(0)}`));
  cont.appendChild(bandWrap);
  const degenerada = lo <= 0 || hi >= 100;
  cont.append(el("div", "font-size:10.5px;color:#9a948a;margin-top:8px",
    "Este rango marca qué tan seguros estamos del resultado aquí: cuanto más ancho, menos certeza. El centro es el 50%, la raya del empate." +
    (degenerada ? " Banda al máximo: municipio pequeño, incertidumbre extrema." : "")));
  // Accesibilidad: la gráfica es decorativa para lectores de pantalla salvo este resumen.
  cont.setAttribute("role", "img");
  cont.setAttribute("aria-label",
    `Pronóstico segunda vuelta: De la Espriella ${esp.toFixed(0)} por ciento, ` +
    `Cepeda ${cep.toFixed(0)} por ciento. Banda 95% de la cuota de De la Espriella: ` +
    `${lo.toFixed(0)} a ${hi.toFixed(0)} por ciento.`);
  return cont;
}

// "BOGOTA. D.C., BOGOTA D.C." → "Bogotá D.C." no es recuperable (el dato viene sin tildes),
// pero sí: Title Case, normalizar "D.C." y omitir el departamento cuando duplica al municipio.
function titleCase(s: string): string {
  return (s || "").toLowerCase()
    .replace(/(^|[\s(.-])([a-záéíóúñü])/g, (_, p, c) => p + c.toUpperCase())
    .replace(/\bD\.?\s*C\.?/gi, "D.C.").replace(/\.\s*D\.C\./g, " D.C.");
}
function tituloPopup(ev: any): string {
  const a = ev?.graphic?.attributes || {};
  const m = titleCase(a.mun_nombre), d = titleCase(a.dep_nombre);
  const igual = !d || m.replace(/[.\s]/g, "") === d.replace(/[.\s]/g, "");
  return igual ? m : `${m}, ${d}`;
}

export function popupRico() {
  return new PopupTemplate({
    title: tituloPopup as any,
    overwriteActions: true,
    actions: [] as any,
    expressionInfos: [
      { name: "rango", title: "rango", expression: "Round($feature.pred_lo,0)+'% – '+Round($feature.pred_hi,0)+'%'" },
      { name: "comp", title: "comp", expression:
        // Competitividad derivada de la BANDA, no solo del punto: si el intervalo cruza el 50%,
        // la carrera es incierta aunque el punto esté lejos (coherente con 'lectura').
        "var p=$feature.pred_esp_r2; var lo=$feature.pred_lo; var hi=$feature.pred_hi;" +
        "var cruza=(lo<50 && hi>50); var m=Abs(p-50)*2;" +
        "When(cruza && m<8,'voto a voto', cruza,'muy reñido, podría voltearse', m<25,'ventaja clara','ventaja amplia')" },
      { name: "lectura", title: "lectura", expression:
        // p>=50 (no p>50) para empatar el desempate con el campo ganador_pred del dato (50.0 → Espriella).
        "var p=$feature.pred_esp_r2; var lo=$feature.pred_lo; var hi=$feature.pred_hi;" +
        "var lider=IIf(p>=50,'De la Espriella','Cepeda');" +
        "return lider+' lidera aquí con '+Round(p,0)+'%, '+IIf(lo>50 || hi<50,'y el margen aguanta','pero está tan parejo que podría irse para cualquiera')" },
    ],
    content: [
      { type: "text", text:
        "<span style='color:#cbb'>{expression/lectura}.</span> Qué tan reñido: <b>{expression/comp}</b>. " +
        "Cluster: <b>{cluster_label}</b> · Abstención: <b>{abstencion_pct}%</b>." },
      new CustomContent({ outFields: ["*"], creator: (e: any) => grafico((e?.graphic?.attributes) || (e?.attributes) || {}) }),
    ],
  });
}
