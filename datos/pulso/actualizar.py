"""Pulso de la disciplina: datos abiertos sobre la relevancia y adopción de la economía de la vivienda.

Fuentes (sin claves de acceso):
  • OpenAlex (CC0): producción científica por año, región y método.
  • BIS, Residential property prices (bulk CSV): índices oficiales por economía y su metodología declarada.
La foto fija de Google Trends (tendencias.csv) se actualiza a mano: Trends no tiene API pública abierta.

    python datos/pulso/actualizar.py            # escribe datos/pulso/pulso.json
Si una fuente falla, conserva el bloque anterior de pulso.json y lo marca en «avisos».
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "pulso.json"
OA = "https://api.openalex.org/works?"
UA = {"User-Agent": "vivienda-mx-latam (curso abierto; https://github.com/Tejedaxyz/Economia-de-La-Vivienda)"}

# Ficha de medición: consulta de vivienda en título o resumen (OpenAlex, búsqueda de frase).
VIVIENDA = ('"house prices" OR "house price" OR "housing market" OR "housing markets" OR "housing affordability" '
            'OR "housing demand" OR "housing supply" OR "housing economics" OR "residential property prices" '
            'OR "precio de la vivienda" OR "precios de la vivienda" OR "mercado de vivienda" OR "mercado de la vivienda" '
            'OR "vivienda asequible" OR "mercado inmobiliario" OR "mercado imobiliário" OR "preço dos imóveis" '
            'OR "preços dos imóveis" OR "mercado habitacional"')
ECON = "primary_topic.field.id:20"            # Economics, Econometrics and Finance
METODOS = {                                     # métodos que el curso enseña (consulta adicional en título o resumen)
    "hedonicos": '"hedonic"',
    "ventas_repetidas": '"repeat sales" OR "repeat-sales"',
    "espacial": '"spatial econometric" OR "spatial autoregressive" OR "spatial lag" OR "spatial error"',
    "aprendizaje_automatico": '"machine learning" OR "random forest" OR "gradient boosting" OR "neural network" OR "automated valuation"',
    "costo_uso": '"user cost"',
    "credito": '"credit conditions" OR "mortgage credit" OR "credit supply"',
    "causal": '"difference-in-differences" OR "regression discontinuity" OR "instrumental variable" OR "natural experiment"',
}
LATAM = ["MX", "BR", "AR", "CL", "CO", "PE", "UY", "EC", "BO", "PY", "VE", "CR", "PA", "GT", "HN", "SV", "NI", "DO", "CU", "PR", "JM", "TT"]
REGION = {**{c: "América Latina y el Caribe" for c in LATAM},
          **{c: "Norteamérica" for c in ["US", "CA"]},
          **{c: "Europa" for c in "GB DE FR IT ES NL BE AT CH SE NO DK FI IE PT PL CZ HU GR RO SK SI HR BG LT LV EE LU IS CY MT RS UA TR RU".split()},
          **{c: "Asia oriental y Pacífico" for c in "CN JP KR TW HK SG MY TH ID PH VN AU NZ MO".split()},
          **{c: "Asia meridional" for c in "IN PK BD LK NP".split()},
          **{c: "Medio Oriente y África" for c in "IL SA AE QA IR EG ZA NG KE GH MA TN JO LB KW OM DZ ET".split()}}


def oa(filtro: str, **extra):
    params = {"filter": filtro, **extra}
    for intento in range(4):
        try:
            req = urllib.request.Request(OA + urllib.parse.urlencode(params), headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception:
            if intento == 3:
                raise
            time.sleep(2 * (intento + 1))


def por_anio(filtro: str) -> dict[int, int]:
    r = oa(filtro, group_by="publication_year")
    return {int(g["key"]): int(g["count"]) for g in r["group_by"] if str(g["key"]).isdigit()}


def openalex(ult: int) -> dict:
    v = f"title_and_abstract.search:{VIVIENDA}"
    rango = f"publication_year:2000-{ult}"
    viv = por_anio(f"{v},{rango}")
    viv_econ = por_anio(f"{v},{ECON},{rango}")
    econ = por_anio(f"{ECON},{rango}")
    latam = por_anio(f"{v},{rango},authorships.institutions.country_code:{'|'.join(LATAM)}")
    anios = list(range(2000, ult + 1))
    serie = [{"anio": a, "vivienda": viv.get(a, 0), "vivienda_econ": viv_econ.get(a, 0), "econ": econ.get(a, 0),
              "latam": latam.get(a, 0)} for a in anios]
    # Regiones y países: últimos cinco años completos (participaciones; un artículo con coautores de dos países cuenta en ambos)
    ventana = f"publication_year:{ult - 4}-{ult}"
    paises = oa(f"{v},{ventana}", group_by="authorships.institutions.country_code", per_page=200)["group_by"]
    paises = [{"pais": g["key"].split("/")[-1].upper(), "nombre": g["key_display_name"], "n": int(g["count"])}
              for g in paises if g["key"] and g["key"] != "unknown"]
    reg: dict[str, int] = {}
    for p in paises:
        r = REGION.get(p["pais"], "Otras")
        reg[r] = reg.get(r, 0) + p["n"]
    total_v = sum(viv.get(a, 0) for a in range(ult - 4, ult + 1))
    # Métodos: dos quinquenios para comparar
    met = {}
    for k, frase in METODOS.items():
        a = oa(f"{v},title_and_abstract.search:{frase},publication_year:2005-2009", per_page=1)["meta"]["count"]
        b = oa(f"{v},title_and_abstract.search:{frase},publication_year:{ult - 4}-{ult}", per_page=1)["meta"]["count"]
        met[k] = {"antes": a, "ahora": b}
    base_a = sum(viv.get(a, 0) for a in range(2005, 2010))
    return {"serie": serie, "ventana": [ult - 4, ult], "obras_ventana": total_v,
            "paises": sorted(paises, key=lambda p: -p["n"])[:25], "regiones": dict(sorted(reg.items(), key=lambda x: -x[1])),
            "latam_paises": sorted([p for p in paises if p["pais"] in LATAM], key=lambda p: -p["n"]),
            "metodos": met, "base_metodos": {"antes": base_a, "ahora": total_v, "antes_rango": [2005, 2009]},
            "consulta": VIVIENDA, "campo_economia": "OpenAlex field 20: Economics, Econometrics and Finance"}


def bis_csv(nombre: str) -> list[dict]:
    url = f"https://data.bis.org/static/bulk/{nombre}_csv_flat.zip"
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    with z.open(z.namelist()[0]) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")))


def cod(x: str) -> str:
    return (x or "").split(":", 1)[0].strip()


def nom(x: str) -> str:
    return (x or "").split(":", 1)[-1].strip()


CLASES = [  # métodos declarados en la descripción de compilación (DATA_COMP) de cada serie del BIS
    ("hedonico", r"hedonic"),
    ("ventas_repetidas", r"repeat(ed)?[- ]?sales?"),
    ("spar", r"\bspar\b|sale price appraisal ratio"),
    ("estratificacion", r"stratif|mix(ed)?[- ]adjust"),
    ("tasacion", r"apprais|valuation"),
    ("promedio", r"average|\bmean\b|median|asking"),
]
AJUSTE = {"hedonico", "ventas_repetidas", "spar", "estratificacion"}


def bis() -> dict:
    spp = bis_csv("WS_SPP")
    ult: dict[str, dict] = {}
    for r in spp:
        if cod(r["VALUE:Value"]) == "R" and cod(r["UNIT_MEASURE:Unit of measure"]) == "771" and r["OBS_VALUE:Observation Value"]:
            area = r["REF_AREA:Reference area"]
            if len(cod(area)) != 2 or not cod(area).isalpha() or cod(area).startswith("X"):   # sin agregados (XW mundo, XM zona euro)
                continue
            t = r["TIME_PERIOD:Time period or range"]
            if area not in ult or t > ult[area]["t"]:
                ult[area] = {"t": t, "v": float(r["OBS_VALUE:Observation Value"])}
    economias = sorted([{"pais": cod(a), "nombre": nom(a), "periodo": d["t"], "real_anual": round(d["v"], 2)} for a, d in ult.items()],
                       key=lambda e: e["real_anual"])
    dpp = bis_csv("WS_DPP")
    met: dict[str, set] = {}
    comp: dict[str, set] = {}
    con_texto: set = set()
    puro: set = set()
    paises: set = set()
    for r in dpp:
        a = cod(r["REF_AREA:Reference area"])
        if len(a) != 2 or not a.isalpha() or a.startswith("X"):
            continue
        paises.add(a)
        comp.setdefault(a, set()).add(nom(r["COMPILING_ORG:Compiling agency"]))
        if cod(r["PRICED_UNIT:Priced unit"]) == "6":          # «pure price»: el compilador declara ajuste de calidad
            puro.add(a)
        txt = (r.get("DATA_COMP:Data compilation") or "").lower()
        if txt.strip():
            con_texto.add(a)
            for k, pat in CLASES:
                if re.search(pat, txt):
                    met.setdefault(a, set()).add(k)
    ajuste = {a for a in paises if met.get(a, set()) & AJUSTE or a in puro}
    cuenta = {k: sum(1 for a in paises if k in met.get(a, set())) for k, _ in CLASES}
    compiladores = {}
    for a in paises:
        for c in comp.get(a, ()):
            compiladores[c] = compiladores.get(c, 0) + 1
    nombres = {cod(r["REF_AREA:Reference area"]): nom(r["REF_AREA:Reference area"]) for r in dpp}
    tabla = sorted([{"pais": a, "nombre": nombres.get(a, a), "metodos": [k for k, _ in CLASES if k in met.get(a, set())],
                     "ajuste_calidad": a in ajuste, "compiladores": sorted(comp.get(a, set()))} for a in paises], key=lambda x: x["nombre"])
    return {"economias_spp": economias, "n_spp": len(economias), "n_dpp": len(paises), "con_descripcion": len(con_texto),
            "metodos_cuenta": cuenta, "con_ajuste_calidad": len(ajuste),
            "compiladores": dict(sorted(compiladores.items(), key=lambda x: -x[1])), "tabla": tabla}


def main() -> int:
    previo = json.loads(SALIDA.read_text(encoding="utf-8")) if SALIDA.exists() else {}
    hoy = dt.date.today()
    ult = hoy.year - 1 if hoy.month >= 3 else hoy.year - 2      # último año completo y razonablemente indexado
    out = {"actualizado": hoy.isoformat(), "avisos": []}
    for clave, f in (("openalex", lambda: openalex(ult)), ("bis", bis)):
        try:
            out[clave] = f()
        except Exception as e:                                   # se conserva la última foto buena
            out[clave] = previo.get(clave)
            out["avisos"].append(f"{clave}: {type(e).__name__}; se conserva la versión anterior")
    if not out["openalex"] or not out["bis"]:
        print("Sin datos suficientes:", out["avisos"], file=sys.stderr)
        return 1
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"pulso.json actualizado ({hoy}); avisos: {out['avisos'] or 'ninguno'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
