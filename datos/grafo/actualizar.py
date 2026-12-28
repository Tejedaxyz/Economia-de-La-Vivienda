"""Grafo de la narrativa: hacia dónde va la conversación mundial sobre vivienda y quién la mueve.

Fuentes abiertas, sin claves:
  • OpenAlex (CC0): narrativas (frases en título o resumen) en tres ventanas, presencia latinoamericana por narrativa,
    instituciones más activas, coautoría entre instituciones y su especialización temática.
  • BIS, discursos de banqueros centrales (descarga masiva): con qué marcos hablan de vivienda los bancos centrales.

    python datos/grafo/actualizar.py        # escribe datos/grafo/grafo.json
Si una fuente falla, conserva el bloque anterior y lo anota en «avisos».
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
sys.path.insert(0, str(AQUI.parent / "pulso"))
import actualizar as P  # noqa: E402  (misma consulta de vivienda y regiones que el Pulso)

SALIDA = AQUI / "grafo.json"
N_INST = 110          # instituciones con más artículos de vivienda en la ventana reciente
N_LATAM = 18          # más las principales de América Latina, para que la región sea visible
MIN_OBRAS = 60        # umbral de tamaño: narrativas más pequeñas dan tasas de crecimiento ruidosas
# Narrativas: frases en título o resumen, dentro de los artículos de vivienda (inglés, con español y portugués clave).
# Los temas de OpenAlex son demasiado gruesos aquí: «Housing Market and Economics» reúne la mitad de los artículos.
NARRATIVAS = {
    "asequibilidad": '"housing affordability" OR "affordable housing" OR "price-to-income" OR "vivienda asequible" OR "habitação acessível"',
    "oferta": '"housing supply" OR "zoning" OR "land use regulation" OR "building permits" OR "upzoning"',
    "financiarizacion": '"financialization" OR "financialisation" OR "institutional investors" OR "real estate investment trust" OR "build-to-rent"',
    "clima": '"climate" OR "flood" OR "energy efficiency" OR "wildfire" OR "sea level"',
    "informalidad": '"informal settlement" OR "informal settlements" OR "informal housing" OR "self-built" OR "slum" OR "favela" OR "vivienda informal" OR "autoconstrucción"',
    "alquiler": '"rental market" OR "rent control" OR "eviction" OR "tenants" OR "alquiler" OR "arrendamiento" OR "aluguel"',
    "renta_corta": '"airbnb" OR "short-term rental" OR "short-term rentals"',
    "sinhogar": '"homelessness" OR "homeless"',
    "migracion": '"migration" OR "immigrants" OR "remote work" OR "working from home" OR "telework"',
    "monetaria": '"monetary policy" OR "interest rate" OR "interest rates"',
    "credito": '"mortgage credit" OR "macroprudential" OR "loan-to-value" OR "credit conditions" OR "mortgage lending"',
    "ia": '"machine learning" OR "artificial intelligence" OR "automated valuation" OR "deep learning" OR "big data"',
    "desigualdad": '"inequality" OR "housing wealth" OR "intergenerational" OR "wealth gap"',
    "demografia": '"ageing" OR "aging population" OR "older adults" OR "household formation" OR "demographic change"',
    "social": '"social housing" OR "public housing" OR "housing subsidy" OR "housing subsidies" OR "vivienda social" OR "habitação social"',
    "segregacion": '"gentrification" OR "segregation" OR "displacement"',
    "transporte": '"transit" OR "commuting" OR "accessibility" OR "transport"',
    "suelo": '"land value capture" OR "land value" OR "property tax" OR "land tax"',
    "pandemia": '"covid" OR "pandemic"',
}
DISCURSOS = "https://www.bis.org/pages/download-central-bankers-speeches/speeches.zip"
MARCOS = {   # marcos con que un discurso trata la vivienda (texto en inglés, minúsculas)
    "estabilidad": r"financial stability|macroprudential|systemic risk|loan-to-value|debt-to-income|\bltv\b|\bdti\b",
    "tasas": r"mortgage rates?|interest rates?",
    "deuda": r"household debt|household indebtedness|leverage",
    "oferta": r"housing supply|supply of housing|construction|zoning|planning permi|building permits",
    "alquiler": r"\brents?\b|rental",
    "asequibilidad": r"affordab",
    "migracion": r"migration|immigra|population growth",
    "clima": r"climate|flood|energy efficien|physical risk|transition risk",
    "desigualdad": r"inequality|wealth distribution|distributional",
    "digital": r"fintech|artificial intelligence|machine learning|big data|digitali",
}
VIV_DISCURSO = r"\bhousing\b|house prices?|home prices?|residential (?:real estate|property)|mortgage|property prices?|real estate"
PERIODOS = [(2005, 2009), (2010, 2014), (2015, 2019), (2020, 2022), (2023, 2026)]


def grupos(filtro: str, por: str, n: int = 200) -> list[dict]:
    r = P.oa(filtro, group_by=por, per_page=n)
    return [g for g in r["group_by"] if g["key"] and g["key"] != "unknown"]


def idc(x: str) -> str:
    return x.split("/")[-1]


def instituciones(ids: list[str]) -> dict:
    meta = {}
    for k in range(0, len(ids), 50):
        lote = "|".join(ids[k:k + 50])
        url = "https://api.openalex.org/institutions?" + urllib.parse.urlencode(
            {"filter": f"openalex:{lote}", "per-page": 50, "select": "id,display_name,country_code,type"})
        for intento in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=P.UA), timeout=60) as r:
                    for i in json.load(r)["results"]:
                        meta[idc(i["id"])] = {"n": i["display_name"], "c": i.get("country_code") or "", "t": i.get("type") or ""}
                break
            except Exception:
                if intento == 3:
                    raise
                time.sleep(2 * (intento + 1))
    return meta


def openalex(ult: int) -> dict:
    v = f"title_and_abstract.search:{P.VIVIENDA}"
    ventanas = [(ult - 8, ult - 6), (ult - 5, ult - 3), (ult - 2, ult)]
    cnt = lambda f: P.oa(f, per_page=1)["meta"]["count"]
    tot = [cnt(f"{v},publication_year:{a}-{b}") for a, b in ventanas]
    latam_f = f"authorships.institutions.country_code:{'|'.join(P.LATAM)}"
    tot_lat = cnt(f"{v},publication_year:{ventanas[2][0]}-{ventanas[2][1]},{latam_f}")
    temas = []
    for k, frase in NARRATIVAS.items():
        f = f"{v},title_and_abstract.search:{frase}"
        n = [cnt(f"{f},publication_year:{a}-{b}") for a, b in ventanas]
        lat = cnt(f"{f},publication_year:{ventanas[2][0]}-{ventanas[2][1]},{latam_f}")
        s_ = [n[i] / tot[i] for i in range(3)]
        temas.append({"id": k, "n": n, "cuota": [round(100 * x, 3) for x in s_], "consulta": frase,
                      "momento": round(s_[2] / s_[1] - 1, 3) if n[1] else None, "momento_previo": round(s_[1] / s_[0] - 1, 3) if n[0] else None,
                      "latam": lat, "latam_pct": round(100 * lat / n[2], 1) if n[2] else 0, "grande": n[2] >= MIN_OBRAS})
    # Instituciones
    rec = f"{v},publication_year:{ult - 4}-{ult}"
    top = [(idc(g["key"]), int(g["count"])) for g in grupos(rec, "authorships.institutions.id", N_INST)]
    toplat = [(idc(g["key"]), int(g["count"])) for g in grupos(f"{rec},authorships.institutions.country_code:{'|'.join(P.LATAM)}",
                                                                 "authorships.institutions.id", N_LATAM)]
    obras = dict(top)
    for k, c in toplat:
        obras.setdefault(k, c)
    ids = list(obras)
    meta = instituciones(ids)
    conj = set(ids)
    aristas: dict[tuple, int] = {}
    for k in ids:
        for g in grupos(f"{rec},authorships.institutions.id:{k}", "authorships.institutions.id", 200):
            o = idc(g["key"])
            if o != k and o in conj:
                par = tuple(sorted((k, o)))
                aristas[par] = max(aristas.get(par, 0), int(g["count"]))
    espec: dict[str, dict] = {k: {} for k in ids}
    for t, frase in NARRATIVAS.items():
        for g in grupos(f"{rec},title_and_abstract.search:{frase}", "authorships.institutions.id", 200):
            o = idc(g["key"])
            if o in conj:
                espec[o][t] = int(g["count"])
    nodos = [{"id": k, "nombre": meta.get(k, {}).get("n", k), "pais": meta.get(k, {}).get("c", ""), "tipo": meta.get(k, {}).get("t", ""),
              "obras": obras[k], "temas": espec[k]} for k in ids]
    return {"ventanas": ventanas, "totales": tot, "total_latam": tot_lat, "temas": temas, "nodos": nodos,
            "aristas": [[a, b, w] for (a, b), w in sorted(aristas.items()) if w >= 2], "ventana_red": [ult - 4, ult]}


def discursos() -> dict:
    req = urllib.request.Request(DISCURSOS, headers=P.UA)
    with urllib.request.urlopen(req, timeout=600) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    csv.field_size_limit(10 ** 9)
    viv = re.compile(VIV_DISCURSO)
    marcos = {k: re.compile(p) for k, p in MARCOS.items()}
    total = {p: 0 for p in PERIODOS}
    con_viv = {p: 0 for p in PERIODOS}
    cuenta = {p: {k: 0 for k in MARCOS} for p in PERIODOS}
    ultima = ""
    with z.open(z.namelist()[0]) as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", errors="replace")):
            fecha = (row.get("date") or "")[:10]
            if not fecha[:4].isdigit():
                continue
            y = int(fecha[:4])
            per = next((p for p in PERIODOS if p[0] <= y <= p[1]), None)
            if not per:
                continue
            ultima = max(ultima, fecha)
            total[per] += 1
            txt = (row.get("text") or "").lower()
            if len(viv.findall(txt)) >= 5:
                con_viv[per] += 1
                for k, rx in marcos.items():
                    if rx.search(txt):
                        cuenta[per][k] += 1
    return {"periodos": [list(p) for p in PERIODOS], "discursos": [total[p] for p in PERIODOS], "con_vivienda": [con_viv[p] for p in PERIODOS],
            "marcos": {k: [round(100 * cuenta[p][k] / con_viv[p], 1) if con_viv[p] else 0 for p in PERIODOS] for k in MARCOS},
            "ultima_fecha": ultima}


def main() -> int:
    previo = json.loads(SALIDA.read_text(encoding="utf-8")) if SALIDA.exists() else {}
    hoy = dt.date.today()
    ult = hoy.year - 1 if hoy.month >= 3 else hoy.year - 2
    out = {"actualizado": hoy.isoformat(), "avisos": []}
    for clave, f in (("openalex", lambda: openalex(ult)), ("discursos", discursos)):
        try:
            out[clave] = f()
        except Exception as e:
            out[clave] = previo.get(clave)
            out["avisos"].append(f"{clave}: {type(e).__name__}; se conserva la versión anterior")
    if not out["openalex"] or not out["discursos"]:
        print("Sin datos suficientes:", out["avisos"], file=sys.stderr)
        return 1
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"grafo.json actualizado ({hoy}); avisos: {out['avisos'] or 'ninguno'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
