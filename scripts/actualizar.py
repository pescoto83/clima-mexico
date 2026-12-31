"""Actualiza clima_diario.csv (NASA POWER) y pronostico.csv (SMN/CONAGUA). Solo librería estándar."""
import csv, gzip, json, os, sys, time, traceback, urllib.request
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

D = os.path.join(os.path.dirname(__file__), "..", "datos")
HOY = datetime.now(ZoneInfo("America/Mexico_City")).date()
INICIO = date(2023, 1, 1)
REVISION_DIAS = 200  # NASA corrige valores recientes: se vuelven a bajar
C_CLIMA = ["fecha","id_ciudad","ciudad","estado","temp_max_c","temp_min_c","temp_media_c","lluvia_mm"]
C_PRON = ["fecha_consulta","fecha_pronosticada","dias_anticipacion","id_ciudad","ciudad","estado",
          "temp_max_c","temp_min_c","prob_lluvia_pct","lluvia_mm","cielo"]

def leer(n):
    p = os.path.join(D, n)
    if not os.path.exists(p): return []
    with open(p, encoding="utf-8", newline="") as f: return list(csv.DictReader(f))

def guardar(n, cols, filas):
    p = os.path.join(D, n)
    with open(p + ".tmp", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n"); w.writeheader(); w.writerows(filas)
    os.replace(p + ".tmp", p)

def bajar(url, intentos=4):
    for i in range(intentos):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (clima-mexico)"})
            with urllib.request.urlopen(r, timeout=120) as x: b = x.read()
            return gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b
        except Exception as e:
            print(f"  intento {i+1}: {e}", flush=True)
            if i == intentos - 1: raise
            time.sleep(10 * (i + 1))

def clima(ciudades):
    base = {(r["fecha"], r["id_ciudad"]): r for r in leer("clima_diario.csv")}
    con_datos = {k[1] for k in base}
    fallas = []
    for c in ciudades:
        ini = max(INICIO, HOY - timedelta(REVISION_DIAS)) if c["id_ciudad"] in con_datos else INICIO
        url = ("https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M_MAX,T2M_MIN,T2M,PRECTOTCORR"
               f"&community=AG&longitude={c['longitud']}&latitude={c['latitud']}"
               f"&start={ini:%Y%m%d}&end={HOY:%Y%m%d}&format=JSON")
        try:
            p = json.loads(bajar(url))["properties"]["parameter"]
            for d in p["T2M"]:
                v = [p[k].get(d, -999) for k in ("T2M_MAX","T2M_MIN","T2M","PRECTOTCORR")]
                v = ["" if x is None or x <= -900 else x for x in v]
                if all(x == "" for x in v): continue
                f = f"{d[:4]}-{d[4:6]}-{d[6:]}"
                base[(f, c["id_ciudad"])] = dict(zip(C_CLIMA, [f, c["id_ciudad"], c["ciudad"], c["estado"], *v]))
        except Exception as e:
            fallas.append(f"{c['ciudad']}: {e}")
        time.sleep(1)
    guardar("clima_diario.csv", C_CLIMA, [base[k] for k in sorted(base)])
    print("clima_diario:", len(base), "filas; último día", max((k[0] for k in base), default="-"))
    if fallas: raise RuntimeError("NASA: " + "; ".join(fallas))

def pronostico(ciudades):
    previas = leer("pronostico.csv")
    hoy = HOY.isoformat()
    # Se conserva la primera consulta del día; la segunda corrida solo es respaldo
    if len({r["id_ciudad"] for r in previas if r["fecha_consulta"] == hoy}) == len(ciudades):
        print("pronostico: ya estaba el de hoy"); return
    datos = json.loads(bajar("https://smn.conagua.gob.mx/tools/GUI/webservices/?method=1"))
    clave = {(int(c["cve_ent"]), int(c["cve_mun"])): c for c in ciudades}
    nuevas, vistas = [], {}
    for r in datos:
        c = clave.get((int(r["ides"]), int(r["idmun"])))
        if not c: continue
        vistas[c["id_ciudad"]] = f"{r['nmun']}, {r['nes']}"
        d = r["dloc"].replace("-", "")[:8]
        f = date(int(d[:4]), int(d[4:6]), int(d[6:]))
        nuevas.append(dict(zip(C_PRON, [hoy, f.isoformat(), (f - HOY).days, c["id_ciudad"], c["ciudad"], c["estado"],
                      r["tmax"], r["tmin"], r["probprec"], r["prec"], r["desciel"]])))
    print("municipios SMN:", vistas)
    filas = [r for r in previas if r["fecha_consulta"] != hoy] + nuevas
    filas.sort(key=lambda r: (r["fecha_consulta"], r["id_ciudad"], r["fecha_pronosticada"]))
    guardar("pronostico.csv", C_PRON, filas)
    print("pronostico:", len(nuevas), "filas nuevas")
    falta = [c["ciudad"] for c in ciudades if c["id_ciudad"] not in vistas]
    if falta: raise RuntimeError("SMN sin: " + ", ".join(falta))
    if max(r["fecha_pronosticada"] for r in nuevas) < hoy: raise RuntimeError("SMN: pronóstico atrasado")

if __name__ == "__main__":
    cs, ok = leer("ciudades.csv"), True
    for f in (pronostico, clima):
        try: f(cs)
        except Exception: ok = False; traceback.print_exc()
    sys.exit(0 if ok else 1)
