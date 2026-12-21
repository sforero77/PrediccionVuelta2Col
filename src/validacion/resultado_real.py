"""
Baja el resultado real de la segunda vuelta (21-jun-2026) por municipio y lo compara con el pronóstico.

    python src/validacion/resultado_real.py            # data/raw/resultado_2v/*.html (caché) -> salida/resultado_2v.csv
    python src/validacion/resultado_real.py --comparar # salida/pronostico_vs_resultado.json + .csv

Fuente: el preconteo de la Registraduría (boletín final, 99,99 % de mesas), tal como lo publica colombia.com con
«datos suministrados por la Registraduría Nacional del Estado Civil». El sitio de resultados de la Registraduría
(resultados.registraduria.gov.co) ya no responde. El escrutinio coincidió con el preconteo en un 99,997 %.
"""
from __future__ import annotations

import csv
import html
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[2]
CACHE = RAIZ / "data" / "raw" / "resultado_2v"
BASE = "https://www.colombia.com/elecciones/2026/resultados/segunda-vuelta.aspx?C=P2"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (GeoAI LATAM, validación de pronóstico)"


def _get(sufijo: str) -> str:
    destino = CACHE / (re.sub(r"[^0-9A-Za-z]+", "_", sufijo or "nacional") + ".html")
    if destino.exists():
        return destino.read_text(encoding="utf-8")
    for i in range(5):
        try:
            r = S.get(BASE + sufijo, timeout=40)
            r.raise_for_status()
            texto = r.content.decode("utf-8", errors="replace")
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto, encoding="utf-8")
            time.sleep(0.3)
            return texto
        except requests.RequestException:
            time.sleep(3 * (i + 1))
    raise RuntimeError(f"no se pudo bajar {sufijo}")


def _texto(h: str) -> str:
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def _num(s: str) -> int:
    return int(s.replace(",", ""))


def _cifras(h: str) -> dict:
    t = _texto(h)
    esp = re.search(r"ABELARDO DE LA ESPRIELLA [A-ZÁÉÍÓÚÑ ]*?Votos: ([\d,]+)", t) or re.search(r"ABELARDO DE LA ESPRIELLA DEFENSORES DE LA PATRIA ([\d,]+)", t)
    cep = re.search(r"CEPEDA CASTRO [A-ZÁÉÍÓÚÑ ]*?Votos: ([\d,]+)", t) or re.search(r"CEPEDA CASTRO MOVIMIENTO POL.TICO PACTO HIST.RICO ([\d,]+)", t)
    blanco = re.search(r"Votos en blanco ([\d,]+)", t)
    suf = re.search(r"Total sufragantes: ([\d,]+)", t)
    pot = re.search(r"Potencial sufragantes: ([\d,]+)", t)
    mesas = re.search(r"Mesas informadas: ([\d,]+) ([\d.]+) %", t)
    if not (esp and cep):
        raise ValueError("sin cifras")
    return {"esp": _num(esp.group(1)), "cep": _num(cep.group(1)), "blanco": _num(blanco.group(1)) if blanco else 0,
            "sufragantes": _num(suf.group(1)) if suf else None, "potencial": _num(pot.group(1)) if pot else None,
            "mesas_pct": float(mesas.group(2)) if mesas else None}


def bajar():
    nac = _get("")
    deptos = sorted({int(d) for d in re.findall(r"segunda-vuelta\.aspx\?C=P2&(?:amp;)?D=(\d+)", nac)})
    tareas = []
    for d in deptos:
        h = _get(f"&D={d}")
        for m in sorted({int(x) for x in re.findall(rf"D={d}&(?:amp;)?M=(\d+)", h)} - {0}):
            tareas.append((d, m))
    print(f"{len(deptos)} departamentos, {len(tareas)} municipios", flush=True)
    filas = []
    def uno(dm):
        d, m = dm
        try:
            return {"cod_mpio": f"{d:02d}{m:03d}", **_cifras(_get(f"&D={d}&M={m}"))}
        except Exception as e:
            return {"cod_mpio": f"{d:02d}{m:03d}", "error": str(e)}
    with ThreadPoolExecutor(4) as ex:
        filas = list(ex.map(uno, tareas))
    filas.insert(0, {"cod_mpio": "00000", **_cifras(nac)})
    ok = [f for f in filas if "error" not in f]
    salida = RAIZ / "salida" / "resultado_2v.csv"
    with salida.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["cod_mpio", "esp", "cep", "blanco", "sufragantes", "potencial", "mesas_pct"])
        w.writeheader()
        w.writerows(ok)
    print(f"{len(ok)} filas en {salida}; {len(filas) - len(ok)} con error", flush=True)


def comparar():
    import pyarrow.parquet as pq
    pron = {r["cod_mpio"]: r for r in pq.read_table(RAIZ / "salida" / "despliegue" / "pronostico_2026.parquet",
            columns=["cod_mpio", "dane", "dep_nombre", "mun_nombre", "pred_esp_r2", "votantes", "censo"]).to_pylist()}
    real = {r["cod_mpio"]: r for r in csv.DictReader((RAIZ / "salida" / "resultado_2v.csv").open(encoding="utf-8"))}
    resumen = json.loads((RAIZ / "web" / "public" / "data" / "resumen.json").read_text(encoding="utf-8"))
    nac = real["00000"]
    real_nac = 100 * int(nac["esp"]) / (int(nac["esp"]) + int(nac["cep"]))
    filas = []
    for cod, p in pron.items():
        r = real.get(cod)
        if not r:
            continue
        e, c = int(r["esp"]), int(r["cep"])
        if e + c == 0:
            continue
        filas.append({"cod_mpio": cod, "dane": p["dane"], "departamento": p["dep_nombre"], "municipio": p["mun_nombre"],
                      "pronostico_esp": round(p["pred_esp_r2"], 2), "real_esp": round(100 * e / (e + c), 2), "votos_2v": e + c})
    for f in filas:
        f["error_pp"] = round(f["pronostico_esp"] - f["real_esp"], 2)
    import statistics as st
    errores = [abs(f["error_pp"]) for f in filas]
    ponderado = sum(abs(f["error_pp"]) * f["votos_2v"] for f in filas) / sum(f["votos_2v"] for f in filas)
    acierto = sum((f["pronostico_esp"] > 50) == (f["real_esp"] > 50) for f in filas)
    deptos = {}
    for f in filas:
        d = deptos.setdefault(f["departamento"], {"p": 0.0, "e": 0, "v": 0})
        d["p"] += f["pronostico_esp"] * f["votos_2v"]; d["e"] += round(f["real_esp"] * f["votos_2v"] / 100); d["v"] += f["votos_2v"]
    tabla_d = sorted(({"departamento": k, "pronostico_esp": round(v["p"] / v["v"], 2), "real_esp": round(100 * v["e"] / v["v"], 2),
                       "error_pp": round(v["p"] / v["v"] - 100 * v["e"] / v["v"], 2), "votos_2v": v["v"]} for k, v in deptos.items()),
                     key=lambda x: -x["votos_2v"])
    out = {
        "fuente_resultado": "Preconteo de la Registraduría, boletín final (99,99 % de mesas), vía colombia.com",
        "nacional": {"pronostico": resumen["punto"], "banda95": [resumen["lo"], resumen["hi"]], "p_victoria_pronostico": resumen["p_victoria"],
                     "real": round(real_nac, 2), "error_pp": round(resumen["punto"] - real_nac, 2),
                     "votos_esp": int(nac["esp"]), "votos_cep": int(nac["cep"]), "ganador_real": "DE LA ESPRIELLA" if real_nac > 50 else "CEPEDA"},
        "municipios": {"comparados": len(filas), "sin_resultado": len(pron) - len(filas), "error_absoluto_mediano_pp": round(st.median(errores), 2),
                       "error_absoluto_medio_ponderado_pp": round(ponderado, 2), "ganador_acertado": acierto,
                       "ganador_acertado_pct": round(100 * acierto / len(filas), 1),
                       "sesgo_medio_pp": round(st.mean(f["error_pp"] for f in filas), 2)},
        "departamentos": tabla_d,
    }
    (RAIZ / "salida" / "pronostico_vs_resultado.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    with (RAIZ / "salida" / "pronostico_vs_resultado.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    web = {k: out[k] for k in ("fuente_resultado", "nacional", "municipios", "departamentos")}
    web["lista"] = [[f["dane"], f["municipio"], f["departamento"], f["pronostico_esp"], f["real_esp"], f["votos_2v"]] for f in filas]
    (RAIZ / "web" / "public" / "data" / "validacion.json").write_text(json.dumps(web, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("nacional", "municipios")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    comparar() if "--comparar" in sys.argv else bajar()
