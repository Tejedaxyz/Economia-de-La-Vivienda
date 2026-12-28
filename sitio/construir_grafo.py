"""Construye «Grafo de la narrativa» (sitio/grafo.html y en/grafo.html) desde datos/grafo/grafo.json.

    python sitio/construir_grafo.py

La disposición de la red (Fruchterman–Reingold con semilla fija) y la intermediación (Brandes) se calculan
aquí con numpy y Python puro, para no añadir dependencias; el resultado es determinista.
"""
from __future__ import annotations

import html
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos" / "grafo" / "grafo.json"
sys.path.insert(0, str(RAIZ / "datos" / "pulso"))
from actualizar import LATAM, REGION  # noqa: E402

UNIDAD = {"ia": "A5", "clima": "B5", "asequibilidad": "A2", "migracion": "B6", "transporte": "A3", "demografia": "B2",
          "desigualdad": "B3", "oferta": "A4", "monetaria": "B2", "financiarizacion": "B1", "segregacion": "A3", "alquiler": "A2",
          "social": "B3", "informalidad": "B4", "credito": "B1", "suelo": "A3", "renta_corta": "B5", "sinhogar": "B3", "pandemia": "B2"}
NOMBRE = {
 "es": {"ia": "IA y valuación automática", "clima": "Clima y riesgo físico", "asequibilidad": "Asequibilidad", "migracion": "Migración y trabajo remoto",
        "transporte": "Transporte y accesibilidad", "demografia": "Envejecimiento y hogares", "desigualdad": "Desigualdad y riqueza", "oferta": "Oferta y regulación del suelo",
        "monetaria": "Política monetaria y tasas", "financiarizacion": "Financiarización e inversión institucional", "segregacion": "Segregación y gentrificación",
        "alquiler": "Alquiler e inquilinos", "social": "Vivienda social y subsidios", "informalidad": "Informalidad y autoproducción", "credito": "Crédito hipotecario y macroprudencial",
        "suelo": "Valor del suelo e impuesto predial", "renta_corta": "Renta de corto plazo", "sinhogar": "Personas sin hogar", "pandemia": "Pandemia"},
 "en": {"ia": "AI and automated valuation", "clima": "Climate and physical risk", "asequibilidad": "Affordability", "migracion": "Migration and remote work",
        "transporte": "Transport and accessibility", "demografia": "Ageing and households", "desigualdad": "Inequality and wealth", "oferta": "Supply and land-use regulation",
        "monetaria": "Monetary policy and rates", "financiarizacion": "Financialisation and institutional investors", "segregacion": "Segregation and gentrification",
        "alquiler": "Renting and tenants", "social": "Social housing and subsidies", "informalidad": "Informality and self-building", "credito": "Mortgage credit and macroprudential",
        "suelo": "Land value and property tax", "renta_corta": "Short-term rentals", "sinhogar": "Homelessness", "pandemia": "Pandemic"}}
MARCO = {
 "es": {"estabilidad": "Estabilidad financiera", "tasas": "Tasas hipotecarias", "deuda": "Deuda de los hogares", "oferta": "Oferta y construcción", "alquiler": "Alquileres",
        "asequibilidad": "Asequibilidad", "migracion": "Migración y población", "clima": "Clima", "desigualdad": "Desigualdad", "digital": "Digitalización e IA"},
 "en": {"estabilidad": "Financial stability", "tasas": "Mortgage rates", "deuda": "Household debt", "oferta": "Supply and construction", "alquiler": "Rents",
        "asequibilidad": "Affordability", "migracion": "Migration and population", "clima": "Climate", "desigualdad": "Inequality", "digital": "Digitalisation and AI"}}
CORTO = {"es": {"ia": "la IA", "clima": "el clima", "asequibilidad": "la asequibilidad", "migracion": "la migración", "transporte": "el transporte",
                "demografia": "la demografía", "desigualdad": "la desigualdad", "oferta": "la oferta", "informalidad": "la informalidad",
                "renta_corta": "la renta de corto plazo", "social": "la vivienda social", "suelo": "el suelo", "alquiler": "el alquiler",
                "segregacion": "la segregación", "financiarizacion": "la financiarización", "monetaria": "la política monetaria", "credito": "el crédito", "sinhogar": "el sinhogarismo"},
         "en": {"ia": "AI", "clima": "climate", "asequibilidad": "affordability", "migracion": "migration", "transporte": "transport", "demografia": "demography",
                "desigualdad": "inequality", "oferta": "supply", "informalidad": "informality", "renta_corta": "short-term rentals", "social": "social housing",
                "suelo": "land", "alquiler": "renting", "segregacion": "segregation", "financiarizacion": "financialisation", "monetaria": "monetary policy", "credito": "credit", "sinhogar": "homelessness"}}
REG = {"es": {"América Latina y el Caribe": "América Latina", "Norteamérica": "Norteamérica", "Europa": "Europa", "Asia oriental y Pacífico": "Asia y Pacífico", "Otras": "Otras regiones"},
       "en": {"América Latina y el Caribe": "Latin America", "Norteamérica": "North America", "Europa": "Europe", "Asia oriental y Pacífico": "Asia-Pacific", "Otras": "Other regions"}}

T = {
 "es": {"lang": "es", "title": "Grafo de la narrativa · Economía de la Vivienda MX·LatAm", "brand": "← Vivienda&nbsp;MX·LatAm", "home": "./", "pre": "",
  "other": "en/grafo.html", "other_lab": "EN", "other_title": "English version",
  "nav": [("mapa", "Narrativas"), ("region", "América Latina"), ("red", "Red institucional"), ("bancos", "Bancos centrales"), ("accion", "Prioridades"), ("fichas", "Fichas")],
  "h1": "La conversación sobre vivienda gira hacia {a}; América Latina pesa en {b}",
  "lead": "Un grafo de quién investiga qué y cómo cambia la agenda: narrativas que crecen o se apagan, las instituciones que las mueven y lo que dicen los bancos centrales. La idea es separar la predicción (hacia dónde va la conversación) del juicio y la acción (qué priorizar), como en el enfoque de Gans.",
  "upd": "Datos de OpenAlex y de los discursos de banqueros centrales del BIS al {f}; se actualizan cada semana al publicar el sitio.",
  "k1": "crece la participación de «{n}» entre {a} y {b}", "k2": "de los artículos sobre vivienda tiene autores en América Latina ({a}–{b})",
  "k3": "es la presencia latinoamericana en las tres narrativas que más crecen", "k4": "de los discursos de bancos centrales sobre vivienda menciona la digitalización o la IA ({p}), frente a {q} en {r}",
  "s1h": "Mapa de narrativas: tamaño y momento", "s1p": "Cada punto es una narrativa dentro de los artículos de vivienda. Horizontal: su participación en {a}–{b}. Vertical: cuánto cambió esa participación frente a {c}–{d}. Las líneas dividen en cuadrantes por la mediana de tamaño y el cero de crecimiento. En amarillo, las narrativas donde América Latina pesa más que su promedio. Toca un punto para ver sus instituciones en la red.",
  "q": ["Emergentes", "Consolidadas en alza", "Nicho a la baja", "Grandes en retirada"], "xl": "participación en los artículos de vivienda (%, escala logarítmica)", "yl": "cambio de la participación (%)",
  "s2h": "Dónde está y dónde no está América Latina", "s2p": "Presencia latinoamericana por narrativa: porcentaje de artículos con al menos un autor en la región, {a}–{b}. La línea vertical marca el promedio de todos los artículos de vivienda ({m}%).",
  "s3h": "Red institucional: quién mueve la conversación", "s3p": "Las {n} instituciones con más artículos de vivienda en {a}–{b}, más las principales de América Latina. Las une una línea cuando firman al menos dos artículos juntos; el tamaño indica artículos. Elige una narrativa para resaltar a quienes la trabajan.",
  "sueltos": "No se dibujan las {k} que no tienen coautorías frecuentes con las demás; las comunidades separadas de la red principal aparecen en la franja inferior.",
  "aisl": "De las {n} instituciones latinoamericanas del grupo, solo {g} están conectadas a la red principal y {s} no tienen coautorías frecuentes con ninguna otra: la región está casi desconectada de la red mundial de coautoría.", "todas": "Todas", "puentes": "Puentes de la red", "puentes_n": "Instituciones que más conectan comunidades distintas (intermediación).", "lideres": "Quiénes la trabajan más", "aislada": "Sin coautorías frecuentes dentro de este grupo",
  "s4h": "Los bancos centrales: de la estabilidad financiera a los alquileres, la migración y la digitalización", "s4p": "Porcentaje de los discursos de banqueros centrales que tratan la vivienda y mencionan cada marco, por periodo. Un discurso «trata la vivienda» si menciona términos de vivienda al menos cinco veces. {u}",
  "parcial": "El último periodo llega hasta {f}.", "nd": "Discursos sobre vivienda",
  "s5h": "De la predicción a las prioridades", "pred": "Predicción", "juicio": "Juicio", "acc": "Acción para el curso",
  "pred_t": "Crecen más rápido: {e}. Pierden peso: {d}.",
  "juicio_t": "Una narrativa importa para este curso si es grande o crece, si tiene datos latinoamericanos únicos y si el curso ya la enseña. Donde la región tiene poca presencia en una narrativa que crece, hay espacio para contribuir; donde pesa más que el promedio, hay una ventaja que aprovechar.",
  "gap": "Huecos para contribuir (crecen y América Latina pesa menos que su promedio)", "ventaja": "Ventajas regionales (América Latina pesa más que su promedio)",
  "fh": "Fichas de medición",
  "f": [("Narrativas", "OpenAlex (CC0). Artículos de vivienda (misma consulta que el Pulso de la disciplina) que además contienen las frases de cada narrativa en título o resumen; las consultas exactas están en datos/grafo/actualizar.py. Participación = artículos de la narrativa / artículos de vivienda del periodo. Ventanas de tres años: {w}. Una mención no implica que la narrativa sea central en el artículo; un artículo puede estar en varias narrativas."),
        ("América Latina", "Artículos con al menos una institución de autor en América Latina y el Caribe. OpenAlex indexa mejor la literatura en inglés; los términos en español y portugués lo compensan solo en parte, así que la presencia regional está subestimada."),
        ("Red", "Coautoría entre instituciones en {a}–{b}: número de artículos de vivienda firmados en conjunto (umbral: dos). Disposición: algoritmo de fuerzas con semilla fija. Intermediación: betweenness de Brandes sobre la red sin pesos. La red cubre instituciones académicas sobre todo; los organismos de política publican mucho fuera de OpenAlex."),
        ("Bancos centrales", "BIS, Central bankers' speeches (descarga masiva). Marcos detectados con expresiones regulares en inglés sobre el texto completo; las expresiones están en datos/grafo/actualizar.py."),
        ("Prioridades", "Reglas explícitas: emergente = participación con crecimiento mayor que la mediana; hueco = emergente con presencia latinoamericana menor que el promedio; ventaja = presencia mayor que el promedio. La unidad del curso es la que enseña las herramientas de cada narrativa.")],
  "src": "Datos y código: datos/grafo/ y sitio/construir_grafo.py en el repositorio.", "back": "volver al curso", "foot": "Grafo de la narrativa"},
 "en": {"lang": "en", "title": "Narrative graph · Housing Economics MX·LatAm", "brand": "← Housing&nbsp;MX·LatAm", "home": "./", "pre": "../",
  "other": "../grafo.html", "other_lab": "ES", "other_title": "Versión en español",
  "nav": [("mapa", "Narratives"), ("region", "Latin America"), ("red", "Institutional network"), ("bancos", "Central banks"), ("accion", "Priorities"), ("fichas", "Measurement")],
  "h1": "The housing conversation is turning to {a}; Latin America weighs in on {b}",
  "lead": "A graph of who researches what and how the agenda shifts: narratives that grow or fade, the institutions that move them and what central banks say. The aim is to separate prediction (where the conversation is going) from judgment and action (what to prioritise), as in Gans's approach.",
  "upd": "OpenAlex and BIS central bankers' speeches data as of {f}; refreshed weekly when the site is published.",
  "k1": "growth in the share of «{n}» between {a} and {b}", "k2": "of housing papers have authors in Latin America ({a}–{b})",
  "k3": "is Latin America's presence in the three fastest-growing narratives", "k4": "of central bank speeches on housing mention digitalisation or AI ({p}), versus {q} in {r}",
  "s1h": "Narrative map: size and momentum", "s1p": "Each point is a narrative within housing papers. Horizontal: its share in {a}–{b}. Vertical: how much that share changed versus {c}–{d}. Lines split quadrants at the median size and zero growth. In yellow, narratives where Latin America weighs more than its average. Tap a point to see its institutions in the network.",
  "q": ["Emerging", "Established and rising", "Niche and fading", "Large and receding"], "xl": "share of housing papers (%, log scale)", "yl": "change in share (%)",
  "s2h": "Where Latin America is, and where it is not", "s2p": "Latin American presence by narrative: share of papers with at least one author in the region, {a}–{b}. The vertical line marks the average across all housing papers ({m}%).",
  "s3h": "Institutional network: who moves the conversation", "s3p": "The {n} institutions with most housing papers in {a}–{b}, plus Latin America's leading ones. A line joins two institutions that co-sign at least two papers; size shows papers. Pick a narrative to highlight who works on it.",
  "sueltos": "The {k} with no frequent co-authorship with the rest are not drawn; communities separate from the main network appear in the bottom strip.",
  "aisl": "Of the group's {n} Latin American institutions, only {g} are connected to the main network and {s} have no frequent co-authorship with any other: the region is almost disconnected from the global co-authorship network.", "todas": "All", "puentes": "Network bridges", "puentes_n": "Institutions that best connect different communities (betweenness).", "lideres": "Who works on it most", "aislada": "No frequent co-authorship within this group",
  "s4h": "Central banks: from financial stability to rents, migration and digitalisation", "s4p": "Share of central bankers' speeches that deal with housing and mention each frame, by period. A speech «deals with housing» if it mentions housing terms at least five times. {u}",
  "parcial": "The last period runs to {f}.", "nd": "Speeches on housing",
  "s5h": "From prediction to priorities", "pred": "Prediction", "juicio": "Judgment", "acc": "Action for the course",
  "pred_t": "Growing fastest: {e}. Losing weight: {d}.",
  "juicio_t": "A narrative matters for this course if it is large or growing, if it has unique Latin American data and if the course already teaches it. Where the region has little presence in a growing narrative there is room to contribute; where it weighs more than average there is an advantage to build on.",
  "gap": "Gaps to contribute to (growing, and Latin America below its average)", "ventaja": "Regional advantages (Latin America above its average)",
  "fh": "Measurement sheets",
  "f": [("Narratives", "OpenAlex (CC0). Housing papers (same query as the Pulse of the field) that also contain each narrative's phrases in title or abstract; exact queries are in datos/grafo/actualizar.py. Share = narrative papers / housing papers in the period. Three-year windows: {w}. A mention does not mean the narrative is central to the paper; a paper can be in several narratives."),
        ("Latin America", "Papers with at least one author institution in Latin America and the Caribbean. OpenAlex covers English-language literature better; Spanish and Portuguese terms only partly offset this, so regional presence is underestimated."),
        ("Network", "Co-authorship between institutions in {a}–{b}: number of housing papers signed together (threshold: two). Layout: force-directed with a fixed seed. Betweenness: Brandes on the unweighted network. The network covers mostly academic institutions; policy bodies publish much outside OpenAlex."),
        ("Central banks", "BIS, Central bankers' speeches (bulk download). Frames detected with English regular expressions on the full text; the expressions are in datos/grafo/actualizar.py."),
        ("Priorities", "Explicit rules: emerging = share growth above the median; gap = emerging with Latin American presence below average; advantage = presence above average. The course unit is the one that teaches each narrative's tools.")],
  "src": "Data and code: datos/grafo/ and sitio/construir_grafo.py in the repository.", "back": "back to the course", "foot": "Narrative graph"}}

CSS = (RAIZ / "sitio/construir_pulso.py").read_text(encoding="utf-8").split('CSS = r"""', 1)[1].split('"""', 1)[0] + r"""
.sc text{font-size:12px}
.sc .pt{stroke:var(--line);stroke-width:1.5;cursor:pointer}
.sc .pt.al{fill:var(--y);stroke:#111}
.sc .pt.ot{fill:var(--bg)}
.sc .pt.sel{stroke-width:4}
.sc .ql{font-weight:800;fill:var(--ink)!important;font-size:12.5px;letter-spacing:.04em;text-transform:uppercase}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}
.chips button{min-height:40px;padding:0 12px;border:2px solid var(--line);background:var(--bg);cursor:pointer;font:inherit;font-size:13.5px;font-weight:700}
.chips button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
.net{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,19em);gap:18px;align-items:start}
@media(max-width:900px){.net{grid-template-columns:minmax(0,1fr)}}
#g{width:100%;height:auto;display:block;touch-action:manipulation}
#g line{stroke:var(--rule);stroke-width:.8}
#g line.on{stroke:var(--mute);stroke-width:1.2}
#g circle{stroke:var(--bg);stroke-width:1;cursor:pointer;transition:opacity .2s}
#g circle.dim{opacity:.12}
#g circle.pk{stroke:var(--ink);stroke-width:2.5}
.side ol{margin:6px 0 16px;padding-left:1.3em;font-size:14px}
.side li{margin:3px 0}
.side small{color:var(--mute)}
#info{border:2px solid var(--line);padding:10px 12px;font-size:14px;min-height:3.2em;margin-bottom:14px}
.leg2{display:flex;flex-wrap:wrap;gap:12px;font-size:13px;margin:8px 0 0}
.leg2 i{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px;vertical-align:-1px;border:1px solid var(--line)}
.hm{border-collapse:collapse;width:100%;font-size:14px}
.hm td,.hm th{border:1px solid var(--rule);padding:7px 8px;text-align:center}
.hm th:first-child,.hm td:first-child{text-align:left}
.hm td b{font-variant-numeric:tabular-nums}
.pja{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
@media(max-width:900px){.pja{grid-template-columns:minmax(0,1fr)}}
.pja>div{border:2px solid var(--line);padding:14px 16px}
.pja h3{font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--mute)}
.pja ul{margin:6px 0 10px;padding-left:1.2em;font-size:14.5px}
"""


def region(c: str) -> str:
    r = REGION.get(c, "Otras")
    return r if r in ("América Latina y el Caribe", "Norteamérica", "Europa", "Asia oriental y Pacífico") else "Otras"


def disposicion(n: int, aristas: list, semilla: int = 7, it: int = 600) -> np.ndarray:
    rng = np.random.default_rng(semilla)
    pos = rng.uniform(-1, 1, (n, 2))
    A = np.zeros((n, n))
    for a, b, w in aristas:
        A[a, b] = A[b, a] = np.log1p(w)
    k = 2.4 / np.sqrt(n)
    t = 0.12
    for _ in range(it):
        d = pos[:, None, :] - pos[None, :, :]
        dist = np.linalg.norm(d, axis=2) + 1e-6
        rep = (k * k / dist ** 2)[:, :, None] * d
        att = (A * dist / k)[:, :, None] * d
        disp = rep.sum(1) - att.sum(1) - 0.06 * pos * np.linalg.norm(pos, axis=1, keepdims=True)   # gravedad leve: nodos aislados no se van
        ln = np.linalg.norm(disp, axis=1, keepdims=True) + 1e-9
        pos += disp / ln * np.minimum(ln, t)
        t *= 0.993
    pos -= pos.min(0)
    pos /= pos.max(0) + 1e-9
    return pos


def componentes(n: int, aristas: list) -> list[list[int]]:
    adj = [set() for _ in range(n)]
    for a, b, _ in aristas:
        adj[a].add(b); adj[b].add(a)
    visto, comps = [False] * n, []
    for i in range(n):
        if visto[i]:
            continue
        pila, c = [i], []
        visto[i] = True
        while pila:
            v = pila.pop(); c.append(v)
            for w in adj[v]:
                if not visto[w]:
                    visto[w] = True; pila.append(w)
        comps.append(sorted(c))
    return sorted(comps, key=lambda c: (-len(c), c[0]))


def intermediacion(n: int, aristas: list) -> list[float]:
    adj = [[] for _ in range(n)]
    for a, b, _ in aristas:
        adj[a].append(b); adj[b].append(a)
    cb = [0.0] * n
    for s in range(n):
        S, P, sig, dist = [], [[] for _ in range(n)], [0] * n, [-1] * n
        sig[s], dist[s] = 1, 0
        Q = deque([s])
        while Q:
            v = Q.popleft(); S.append(v)
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1; Q.append(w)
                if dist[w] == dist[v] + 1:
                    sig[w] += sig[v]; P[w].append(v)
        delta = [0.0] * n
        while S:
            w = S.pop()
            for v in P[w]:
                delta[v] += sig[v] / sig[w] * (1 + delta[w])
            if w != s:
                cb[w] += delta[w]
    return [c / 2 for c in cb]


def preparar(d: dict) -> dict:
    o = d["openalex"]
    nodos = o["nodos"]
    con = {a for a, b, w in o["aristas"]} | {b for a, b, w in o["aristas"]}
    sueltos = [x for x in nodos if x["id"] not in con]
    nodos = [x for x in nodos if x["id"] in con]          # sin coautorías frecuentes: se reportan, no se dibujan
    idx = {x["id"]: i for i, x in enumerate(nodos)}
    ar = [(idx[a], idx[b], w) for a, b, w in o["aristas"] if a in idx and b in idx]
    comps = componentes(len(nodos), ar)
    pos = np.zeros((len(nodos), 2))
    gigante, otros = comps[0], comps[1:]
    def colocar(c, x0, y0, w, h):
        m = {v: i for i, v in enumerate(c)}
        sub = [(m[a], m[b], ww) for a, b, ww in ar if a in m and b in m]
        q = disposicion(len(c), sub) if len(c) > 1 else np.array([[0.5, 0.5]])
        for v, i in m.items():
            pos[v] = [x0 + q[i][0] * w, y0 + q[i][1] * h]
    colocar(gigante, 0.0, 0.0, 1.0, 0.8 if otros else 1.0)     # red principal arriba; comunidades separadas en una franja abajo
    for j, c in enumerate(otros):
        ancho = 1.0 / max(1, len(otros))
        colocar(c, j * ancho + 0.03, 0.88, ancho * 0.6, 0.12)
    lat_total = sum(1 for x in o["nodos"] if x["pais"] in LATAM)
    lat_gig = sum(1 for v in gigante if nodos[v]["pais"] in LATAM)
    bc = intermediacion(len(nodos), ar)
    grado = [0] * len(nodos)
    for a, b, _ in ar:
        grado[a] += 1; grado[b] += 1
    temas = [t for t in o["temas"] if t["grande"] and t["momento"] is not None and t["id"] != "pandemia"]
    med = float(np.median([t["cuota"][2] for t in temas]))
    med_m = float(np.median([t["momento"] for t in temas]))
    prom = round(100 * o["total_latam"] / o["totales"][2], 1)
    return {"o": o, "nodos": nodos, "sueltos": sueltos, "ar": ar, "lat_total": lat_total, "lat_gig": lat_gig, "n_comp": len(comps), "pos": pos, "bc": bc, "grado": grado, "temas": temas, "med": med, "med_m": med_m, "prom": prom}


def pagina(d: dict, L: str, X: dict | None = None) -> str:
    X = X or preparar(d)
    t, e, nm = T[L], html.escape, NOMBRE[L]
    o, temas, prom = X["o"], X["temas"], X["prom"]
    w = o["ventanas"]
    crece = sorted(temas, key=lambda x: -x["momento"])
    top3 = crece[:3]
    baja = [x for x in sorted(temas, key=lambda x: x["momento"]) if x["momento"] < 0][:3]
    ventaja = sorted([x for x in temas if x["latam_pct"] > prom], key=lambda x: -x["latam_pct"])
    huecos = [x for x in temas if x["momento"] > X["med_m"] and x["latam_pct"] < prom]
    al3 = sum(x["latam"] for x in top3) / max(1, sum(x["n"][2] for x in top3)) * 100
    s = d["discursos"]
    dig = s["marcos"]["digital"]
    fmt = (lambda v, k=1: f"{v:.{k}f}") if L == "en" else (lambda v, k=1: f"{v:.{k}f}".replace(".", "."))
    lista = lambda xs: ", ".join(nm[x["id"]] for x in xs)
    corto = CORTO[L]
    y_ = " y " if L == "es" else " and "
    h1 = t["h1"].format(a=y_.join(corto.get(x["id"], nm[x["id"]]) for x in top3[:2]), b=y_.join(corto.get(x["id"], nm[x["id"]]) for x in ventaja[:2]))
    per = lambda p: f"{p[0]}–{p[1]}"
    nodos = X["nodos"]
    js_nodos = [{"n": x["nombre"], "c": x["pais"], "r": REG[L][region(x["pais"])], "al": x["pais"] in LATAM, "o": x["obras"],
                 "x": round(float(X["pos"][i][0]), 4), "y": round(float(X["pos"][i][1]), 4), "b": round(X["bc"][i], 1), "g": X["grado"][i],
                 "t": x["temas"]} for i, x in enumerate(nodos)]
    datos = {"temas": [{"id": x["id"], "l": nm[x["id"]], "u": UNIDAD[x["id"]], "s": x["cuota"][2], "m": round(100 * x["momento"], 1), "al": x["latam_pct"], "n": x["n"][2]} for x in temas],
             "med": X["med"], "med_m": round(100 * X["med_m"], 1), "prom": prom, "nodos": js_nodos, "ar": [[a, b, w_] for a, b, w_ in X["ar"]],
             "reg": REG[L], "q": t["q"], "xl": t["xl"], "yl": t["yl"], "todas": t["todas"], "aislada": t["aislada"], "pre": t["pre"], "loc": "es-MX" if L == "es" else "en-US"}
    filas_hm = "".join(f"<tr><td>{e(MARCO[L][k])}</td>" + "".join(
        f'<td style="background:color-mix(in srgb,var(--ink) {round(v * 0.7)}%,var(--bg));color:{"var(--bg)" if v > 55 else "var(--ink)"}"><b>{round(v)}</b></td>' for v in vals) + "</tr>"
        for k, vals in sorted(s["marcos"].items(), key=lambda kv: -(kv[1][-1] - kv[1][2])))
    filas_hm += f"<tr><td><i>{e(t['nd'])}</i></td>" + "".join(f"<td>{n}</td>" for n in s["con_vivienda"]) + "</tr>"
    cab_hm = "<tr><th></th>" + "".join(f"<th>{per(p)}{'*' if i == len(s['periodos']) - 1 else ''}</th>" for i, p in enumerate(s["periodos"])) + "</tr>"
    li = lambda xs, f: "".join(f'<li>{e(nm[x["id"]])} <a class="u" href="{t["pre"]}diapositivas/{UNIDAD[x["id"]]}/{UNIDAD[x["id"]]}.html">{UNIDAD[x["id"]]}</a> <small>{f(x)}</small></li>' for x in xs)
    gap_li = li(huecos, lambda x: f'{"+" if x["momento"] > 0 else ""}{round(100 * x["momento"])}% · AL {fmt(x["latam_pct"])}%')
    ven_li = li(ventaja, lambda x: f'AL {fmt(x["latam_pct"])}%')
    fichas = "".join(f"<dt>{e(k)}</dt><dd>{e(v.format(w=', '.join(per(p) for p in w), a=o['ventana_red'][0], b=o['ventana_red'][1]))}</dd>" for k, v in t["f"])
    nav = "".join(f'<a href="#{i}">{e(n)}</a>' for i, n in t["nav"])
    chips = f'<button type="button" data-t="" aria-pressed="true">{e(t["todas"])}</button>' + "".join(
        f'<button type="button" data-t="{x["id"]}" aria-pressed="false">{e(nm[x["id"]])}</button>' for x in sorted(temas, key=lambda x: -x["momento"]))
    leg = "".join(f'<span><i style="background:var(--{k})"></i>{e(REG[L][r])}</span>' for r, k in
                  (("América Latina y el Caribe", "c-al"), ("Norteamérica", "c-na"), ("Europa", "c-eu"), ("Asia oriental y Pacífico", "c-as"), ("Otras", "c-ot")))
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t['title'])}</title>
<link rel="alternate" hreflang="es" href="https://tejedaxyz.github.io/Economia-de-La-Vivienda/grafo.html">
<link rel="alternate" hreflang="en" href="https://tejedaxyz.github.io/Economia-de-La-Vivienda/en/grafo.html">
<meta name="description" content="{e(t['lead'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{CSS}
:root{{--c-al:#ffe600;--c-na:light-dark(#111110,#eeeeea);--c-eu:light-dark(#5f5f59,#b5b5ae);--c-as:light-dark(#a3a39c,#7c7c76);--c-ot:light-dark(#d2d2cc,#45453f)}}
</style>
</head>
<body>
<nav class="nav"><div class="in"><a class="brand" href="{t['home']}">{t['brand']}</a><div class="links">{nav}</div><a href="{t['other']}" class="lang" title="{e(t['other_title'])}">{t['other_lab']}</a></div></nav>
<header class="band hero"><div class="in">
<h1>{e(h1)}</h1>
<p>{e(t['lead'])}</p>
<p class="note">{e(t['upd'].format(f=d['actualizado']))}</p>
<div class="kf">
<div><strong>+{round(100 * top3[0]['momento'])}%</strong><span>{e(t['k1'].format(n=nm[top3[0]['id']], a=per(w[1]), b=per(w[2])))}</span></div>
<div><strong>{fmt(prom)}%</strong><span>{e(t['k2'].format(a=w[2][0], b=w[2][1]))}</span></div>
<div class="y"><strong>{fmt(al3)}%</strong><span>{e(t['k3'])}</span></div>
<div><strong>{round(dig[-1])}%</strong><span>{e(t['k4'].format(p=per(s['periodos'][-1]), q=f"{round(dig[2])}%", r=per(s['periodos'][2])))}</span></div>
</div>
</div></header>
<section class="band" id="mapa"><div class="in">
<h2>{e(t['s1h'])}</h2><p class="lead">{e(t['s1p'].format(a=w[2][0], b=w[2][1], c=w[1][0], d=w[1][1]))}</p>
<div class="ch"><svg id="sc" class="sc" role="img" aria-label="{e(t['s1h'])}"></svg></div>
</div></section>
<section class="band" id="region"><div class="in">
<h2>{e(t['s2h'])}</h2><p class="lead">{e(t['s2p'].format(a=w[2][0], b=w[2][1], m=fmt(prom)))}</p>
<div class="ch"><svg id="al" role="img" aria-label="{e(t['s2h'])}"></svg></div>
</div></section>
<section class="band" id="red-s"><div class="in" id="red-in">
<h2 id="red">{e(t['s3h'])}</h2>
<p class="lead">{e(t['s3p'].format(n=len(nodos) + len(X['sueltos']), a=o['ventana_red'][0], b=o['ventana_red'][1]))} {e(t['sueltos'].format(k=len(X['sueltos'])))}</p>
<p class="lead" style="color:var(--ink);font-weight:700">{e(t['aisl'].format(g=X['lat_gig'], n=X['lat_total'], s=sum(1 for x in X['sueltos'] if x['pais'] in LATAM)))}</p>
<div class="chips" id="chips" role="group" aria-label="{e(t['nav'][0][1])}">{chips}</div>
<div class="net"><div class="ch"><svg id="g" role="img" aria-label="{e(t['s3h'])}"></svg><div class="leg2">{leg}</div></div>
<div class="side"><div id="info" aria-live="polite"></div><h3 id="lt">{e(t['puentes'])}</h3><p class="note" id="ln">{e(t['puentes_n'])}</p><ol id="lista"></ol></div></div>
</div></section>
<section class="band" id="bancos"><div class="in">
<h2>{e(t['s4h'])}</h2><p class="lead">{e(t['s4p'].format(u=t['parcial'].format(f=s['ultima_fecha'])))}</p>
<div style="overflow-x:auto"><table class="hm"><thead>{cab_hm}</thead><tbody>{filas_hm}</tbody></table></div>
</div></section>
<section class="band" id="accion"><div class="in">
<h2>{e(t['s5h'])}</h2>
<div class="pja">
<div><h3>{e(t['pred'])}</h3><p>{e(t['pred_t'].format(e=lista(crece[:4]), d=lista(baja)))}</p></div>
<div><h3>{e(t['juicio'])}</h3><p>{e(t['juicio_t'])}</p></div>
<div><h3>{e(t['acc'])}</h3><p style="margin:0;font-weight:700">{e(t['gap'])}</p><ul>{gap_li}</ul><p style="margin:0;font-weight:700">{e(t['ventaja'])}</p><ul>{ven_li}</ul></div>
</div>
</div></section>
<section class="band" id="fichas"><div class="in">
<h2>{e(t['fh'])}</h2><dl class="fi">{fichas}</dl>
<p class="note" style="margin-top:16px">{e(t['src'])} <a href="https://github.com/Tejedaxyz/Economia-de-La-Vivienda/tree/main/datos/grafo">datos/grafo</a> · <a href="{t['home']}">{e(t['back'])}</a></p>
</div></section>
<footer class="band"><div class="in note">{e(t['foot'])} · CC BY 4.0 · sitio/construir_grafo.py</div></footer>
<script>
const D={json.dumps(datos, ensure_ascii=False, separators=(',', ':'))};
{JS}</script>
</body>
</html>
"""


JS = r"""
const $=id=>document.getElementById(id),NS='http://www.w3.org/2000/svg';
const el=(t,a,p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e};
const f1=v=>Number(v).toLocaleString(D.loc,{maximumFractionDigits:1});
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let sel='';
function scatter(){
 const s=$('sc');s.innerHTML='';const W=s.clientWidth||900,nw=W<560,H=nw?440:480,m={l:nw?40:54,r:nw?10:18,t:26,b:42};s.setAttribute('viewBox',`0 0 ${W} ${H}`);s.style.height=H+'px';
 const xs=D.temas.map(t=>Math.log(t.s)),ys=D.temas.map(t=>t.m),x0=Math.min(...xs)-.15,x1=Math.max(...xs)+.15,y0=Math.min(...ys,-10)-8,y1=Math.max(...ys)+10;
 const X=v=>m.l+(Math.log(v)-x0)/(x1-x0)*(W-m.l-m.r),Y=v=>H-m.b-(v-y0)/(y1-y0)*(H-m.t-m.b);
 [1,2,5,10,20].forEach(v=>{if(Math.log(v)>x0&&Math.log(v)<x1){el('line',{x1:X(v),x2:X(v),y1:m.t,y2:H-m.b,class:'ax'},s);el('text',{x:X(v),y:H-m.b+16,'text-anchor':'middle'},s).textContent=v+'%'}});
 for(let v=Math.ceil(y0/20)*20;v<=y1;v+=20){el('line',{x1:m.l,x2:W-m.r,y1:Y(v),y2:Y(v),class:'ax'},s);el('text',{x:m.l-6,y:Y(v)+4,'text-anchor':'end'},s).textContent=(v>0?'+':'')+v}
 el('line',{x1:X(D.med),x2:X(D.med),y1:m.t,y2:H-m.b,class:'brk'},s);el('line',{x1:m.l,x2:W-m.r,y1:Y(0),y2:Y(0),class:'brk'},s);
 const q=[[m.l+6,m.t+2,'start'],[W-m.r-6,m.t+2,'end'],[m.l+6,H-m.b-8,'start'],[W-m.r-6,H-m.b-8,'end']];
 q.forEach(([x,y,a],i)=>el('text',{x,y:y+10,'text-anchor':a,class:'ql'},s).textContent=D.q[i]);
 el('text',{x:(m.l+W-m.r)/2,y:H-6,'text-anchor':'middle'},s).textContent=D.xl;
 const yl=el('text',{x:12,y:(m.t+H-m.b)/2,'text-anchor':'middle',transform:`rotate(-90 12 ${(m.t+H-m.b)/2})`},s);yl.textContent=D.yl;
 const placed=D.temas.map(t=>{const r=5+Math.sqrt(t.n)/5;return [X(t.s)-r,Y(t.m)+4,2*r]});[...D.temas].sort((a,b)=>b.n-a.n).forEach(t=>{const cx=X(t.s),cy=Y(t.m),r=5+Math.sqrt(t.n)/5;
  const c=el('circle',{cx,cy,r,class:'pt '+(t.al>D.prom?'al':'ot')+(sel===t.id?' sel':''),tabindex:0,role:'button','aria-label':`${t.l}: ${f1(t.s)}%, ${t.m>0?'+':''}${f1(t.m)}%`},s);
  el('title',{},c).textContent=`${t.l} · ${f1(t.s)}% · ${t.m>0?'+':''}${f1(t.m)}% · AL ${f1(t.al)}%`;
  const go=()=>{pick(sel===t.id?'':t.id);$('red').scrollIntoView({behavior:'smooth',block:'start'})};c.addEventListener('click',go);c.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}});
  const lab=nw&&t.l.length>22?t.l.slice(0,21)+'…':t.l,right=cx<W*0.68,w=lab.length*6.6,x=right?cx+r+4:cx-r-4-w;let y=cy+4;
  for(const dy of [0,-13,13,-26,26,-39,39]){const yy=cy+4+dy;if(!placed.some(b=>x<b[0]+b[2]&&x+w>b[0]&&Math.abs(yy-b[1])<12)){y=yy;break}}
  placed.push([x,y,w]);el('text',{x:right?x:x+w,y,'text-anchor':right?'start':'end',style:'fill:var(--ink)'},s).textContent=lab});
}
function presencia(){
 const s=$('al');s.innerHTML='';const rows=[...D.temas].sort((a,b)=>b.al-a.al),W=s.clientWidth||900,nw=W<560,bh=16,g=6,m={l:nw?150:250,r:46,t:6,b:20},H=m.t+m.b+rows.length*(bh+g);
 s.setAttribute('viewBox',`0 0 ${W} ${H}`);s.style.height=H+'px';const mx=Math.max(...rows.map(r=>r.al),D.prom)*1.05,X=v=>m.l+v/mx*(W-m.l-m.r);
 rows.forEach((r,i)=>{const y=m.t+i*(bh+g);el('text',{x:m.l-8,y:y+bh-3,'text-anchor':'end',style:'fill:var(--ink)'},s).textContent=nw&&r.l.length>22?r.l.slice(0,21)+'…':r.l;
  el('rect',{x:m.l,y,width:Math.max(1,X(r.al)-m.l),height:bh,class:r.al>D.prom?'hl':'br'},s);el('text',{x:X(r.al)+5,y:y+bh-3},s).textContent=f1(r.al)+'%'});
 el('line',{x1:X(D.prom),x2:X(D.prom),y1:0,y2:H-m.b+4,class:'brk'},s);el('text',{x:X(D.prom),y:H-4,'text-anchor':'middle'},s).textContent=f1(D.prom)+'%';
}
const COL={true:'var(--c-al)'};const colr=n=>n.al?'var(--c-al)':({[D.reg['Norteamérica']]:'var(--c-na)',[D.reg['Europa']]:'var(--c-eu)',[D.reg['Asia oriental y Pacífico']]:'var(--c-as)'}[n.r]||'var(--c-ot)');
function red(){
 const s=$('g');s.innerHTML='';const W=s.clientWidth||800,H=Math.min(W/1.2,720),p=18;s.setAttribute('viewBox',`0 0 ${W} ${H}`);s.style.height=H+'px';
 const X=v=>p+v*(W-2*p),Y=v=>p+v*(H-2*p),mo=Math.max(...D.nodos.map(n=>n.o));
 const act=sel?D.nodos.map(n=>n.t[sel]||0):null,ma=act?Math.max(...act):1;
 D.ar.forEach(([a,b,w])=>{const on=act&&act[a]>0&&act[b]>0;el('line',{x1:X(D.nodos[a].x),y1:Y(D.nodos[a].y),x2:X(D.nodos[b].x),y2:Y(D.nodos[b].y),class:on?'on':'','stroke-opacity':act&&!on?.25:1},s)});
 D.nodos.map((n,i)=>i).sort((a,b)=>D.nodos[b].o-D.nodos[a].o).forEach(i=>{const n=D.nodos[i],v=act?act[i]:n.o,r=act?(v?3+9*Math.sqrt(v/ma):3):3+8*Math.sqrt(n.o/mo);
  const c=el('circle',{cx:X(n.x),cy:Y(n.y),r,fill:colr(n),class:act&&!v?'dim':'',tabindex:0,role:'button','aria-label':n.n},s);el('title',{},c).textContent=`${n.n} (${n.c}) · ${n.o}`;
  const show=()=>{s.querySelectorAll('circle.pk').forEach(x=>x.classList.remove('pk'));c.classList.add('pk');
   $('info').innerHTML=`<b>${esc(n.n)}</b> · ${esc(n.c)} · ${esc(n.r)}<br>${n.o} ${D.loc.startsWith('es')?'artículos':'papers'}${sel?` · ${n.t[sel]||0} ${esc(D.temas.find(t=>t.id===sel).l)}`:''}${n.g?'':`<br><small>${esc(D.aislada)}</small>`}`};
  c.addEventListener('click',show);c.addEventListener('keydown',e=>{if(e.key==='Enter'){show()}})});
 const L=$('lista');
 if(!sel){L.innerHTML=[...D.nodos].sort((a,b)=>b.b-a.b).slice(0,10).map(n=>`<li>${esc(n.n)} <small>${esc(n.c)}</small></li>`).join('');$('lt').textContent=$('lt').dataset.p;$('ln').hidden=false}
 else{const t=D.temas.find(t=>t.id===sel);L.innerHTML=D.nodos.map((n,i)=>[n,act[i]]).filter(x=>x[1]).sort((a,b)=>b[1]-a[1]).slice(0,10).map(([n,v])=>`<li>${esc(n.n)} <small>${esc(n.c)} · ${v}</small></li>`).join('');
  $('lt').textContent=$('lt').dataset.l+': '+t.l;$('ln').hidden=true}
}
function pick(id){sel=id;document.querySelectorAll('#chips button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===id));$('info').textContent='';scatter();red()}
$('lt').dataset.p=$('lt').textContent;$('lt').dataset.l=document.documentElement.lang==='es'?'Quiénes la trabajan más':'Who works on it most';
$('chips').addEventListener('click',e=>{const b=e.target.closest('button');if(b)pick(b.dataset.t)});
function todo(){scatter();presencia();red()}todo();let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(todo,150)});
"""


def main() -> int:
    d = json.loads(DATOS.read_text(encoding="utf-8"))
    X = preparar(d)
    for L, ruta in (("es", RAIZ / "sitio/grafo.html"), ("en", RAIZ / "en/grafo.html")):
        ruta.write_text(pagina(d, L, X), encoding="utf-8")
    print("Escrito: sitio/grafo.html, en/grafo.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
