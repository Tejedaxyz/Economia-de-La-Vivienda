"""Genera el examen de posicionamiento (sitio/nivel.html y en/nivel.html) desde evaluacion/posicionamiento.yaml.

    python evaluacion/construir_nivel.py            # valida y escribe ambas páginas
    python evaluacion/construir_nivel.py --solo-validar

construir.py lo llama también, así que basta con correr ese script.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DIR = RAIZ / "evaluacion"
SITIO = "https://tejedaxyz.github.io/Economia-de-La-Vivienda/"
REPO = "https://github.com/Tejedaxyz/Economia-de-La-Vivienda/blob/main/"
DIMENSIONES = ("teoria", "medicion", "finanzas", "espacio", "politica", "metodos")
UNIDADES = {
    "A1": ("Hechos estilizados y medición de precios", "Stylized facts and price measurement", "labA1_indices.ipynb"),
    "A2": ("Costo de uso, tenencia y demanda", "User cost, tenure and demand", "lab00_costo_uso.ipynb"),
    "A3": ("Equilibrio espacial y economía urbana", "Spatial equilibrium and urban economics", "labA3_gradiente.ipynb"),
    "A4": ("Oferta, suelo y regulación", "Supply, land and regulation", "labA4_oferta.ipynb"),
    "A5": ("Hedónicos, valuación automática e IA", "Hedonics, automated valuation and AI", "labA5_avm.ipynb"),
    "A6": ("Econometría espacial e identificación", "Spatial econometrics and identification", "labA6_espacial.ipynb"),
    "B1": ("Hipotecas, fondos de vivienda e impago", "Mortgages, housing funds and default", "labB1_hipotecas.ipynb"),
    "B2": ("Vivienda y ciclo macroeconómico", "Housing and the business cycle", "labB2_proyecciones.ipynb"),
    "B3": ("Política de vivienda y subsidios", "Housing policy and subsidies", "labB3_localizacion.ipynb"),
    "B4": ("Informalidad, suelo ejidal y titulación", "Informality, ejido land and titling", "labB4_titulacion.ipynb"),
    "B5": ("Frontera: plataformas, clima y trabajo remoto", "Frontier: platforms, climate and remote work", "labB5_renta_corta.ipynb"),
    "B6": ("Búsqueda, movilidad y desempleo", "Search, mobility and unemployment", "labB6_busqueda.ipynb"),
}
ANEXO = {"sec-herramientas", "sec-costo-uso", "sec-cuatro", "sec-demanda", "sec-ciudad", "sec-rosen-roback", "sec-hedonicos", "sec-oferta",
         "sec-espacial", "sec-causal", "sec-series", "sec-hipotecas", "sec-colateral", "sec-incidencia", "sec-ia", "sec-busqueda"}


def cargar() -> dict:
    return yaml.safe_load((DIR / "posicionamiento.yaml").read_text(encoding="utf-8"))


def validar(d: dict) -> list[str]:
    p, vistos = [], set()
    rs = d.get("reactivos", [])
    if not 1 <= len(rs) <= 20:
        p.append(f"debe haber entre 1 y 20 reactivos; hay {len(rs)}")
    niveles = [r.get("nivel") for r in rs]
    if niveles != sorted(niveles):
        p.append("los reactivos deben ir de nivel básico a muy avanzado")
    for L in ("es", "en"):
        if not str(d.get("caso", {}).get(L, "")).strip():
            p.append(f"falta el caso en {L}")
    for r in rs:
        i = r.get("id", "?")
        if i in vistos:
            p.append(f"{i}: id repetido")
        vistos.add(i)
        if r.get("nivel") not in (1, 2, 3, 4):
            p.append(f"{i}: nivel inválido")
        if not r.get("dimensiones") or set(r["dimensiones"]) - set(DIMENSIONES):
            p.append(f"{i}: dimensiones inválidas {r.get('dimensiones')}")
        if not r.get("unidades") or set(r["unidades"]) - set(UNIDADES):
            p.append(f"{i}: unidades inválidas {r.get('unidades')}")
        if r.get("anexo") and r["anexo"] not in ANEXO:
            p.append(f"{i}: sección del anexo desconocida {r['anexo']}")
        for campo in ("contexto", "enunciado", "discusion", "puente"):
            for L in ("es", "en"):
                if not str(r.get(campo, {}).get(L, "")).strip():
                    p.append(f"{i}: falta {campo} en {L}")
        ops = r.get("opciones", [])
        if len(ops) != 4 or sum(bool(o.get("correcta")) for o in ops) != 1:
            p.append(f"{i}: debe tener 4 opciones y una sola correcta")
        for k, o in enumerate(ops):
            for L in ("es", "en"):
                if not str(o.get(L, "")).strip():
                    p.append(f"{i}: opción {k + 1} sin texto en {L}")
                if not o.get("correcta") and not str(o.get("nota", {}).get(L, "")).strip():
                    p.append(f"{i}: la opción incorrecta {k + 1} no explica por qué ({L})")
    for n in (1, 2, 3, 4):
        if niveles.count(n) < 3:
            p.append(f"el nivel {n} necesita al menos 3 reactivos para ubicar")
    return p


def datos(d: dict, L: str) -> dict:
    pref = "" if L == "es" else "en/"
    return {
        "caso": d["caso"][L],
        "items": [{
            "id": r["id"], "n": r["nivel"], "dim": r["dimensiones"], "u": r["unidades"], "anexo": r.get("anexo"),
            "ctx": r["contexto"][L], "q": r["enunciado"][L], "disc": r["discusion"][L], "puente": r["puente"][L],
            "ops": [{"t": o[L], "ok": bool(o.get("correcta")), "nota": o.get("nota", {}).get(L, "")} for o in r["opciones"]],
        } for r in d["reactivos"]],
        "unidades": {u: {"t": v[0] if L == "es" else v[1], "lab": f"{REPO}{pref}labs/{v[2]}"} for u, v in UNIDADES.items()},
    }


TXT = {
    "es": dict(
        lang="es", other="en/nivel.html", other_lab="EN", other_lang="en", other_title="English version", brand="← Vivienda&nbsp;MX·LatAm",
        title="¿Desde dónde empiezo? · Examen de posicionamiento · Economía de la Vivienda MX·LatAm",
        kicker="Examen de posicionamiento", h1="¿Desde dónde empiezas este curso?",
        lead="Veinte preguntas encadenadas en un mismo caso, de lo básico a lo muy avanzado. Al terminar recibes un tablero con tu nivel, tus fortalezas por dimensión y una ruta de estudio hecha para tu campo y tu objetivo. Cada respuesta se discute a fondo: aunque falles, aprendes.",
        facts=["20 preguntas · unos 25 minutos", "4 niveles: básico, intermedio, avanzado y muy avanzado", "No cuenta para la calificación; tus respuestas se quedan en tu navegador"],
        setup="Antes de empezar", profile_q="¿Desde qué campo llegas?", goal_q="¿Qué quieres lograr?", hours_q="Horas por semana que puedes dedicarle",
        profiles={"economia": "Economía", "finanzas": "Finanzas e inmobiliario", "urbanismo": "Urbanismo y arquitectura", "politica": "Política pública", "datos": "Ciencia de datos e IA", "otro": "Otro campo"},
        goals={"completo": "Cursarlo completo", "trabajo": "Aplicarlo a mi trabajo", "investigacion": "Investigar"},
        case_h="El caso", start="Empezar el examen", resume="Ver mi último resultado",
        levels=["Punto de partida", "Básico", "Intermedio", "Avanzado", "Muy avanzado"],
        dims={"teoria": "Teoría económica", "medicion": "Medición y datos", "finanzas": "Finanzas e hipotecas", "espacio": "Ciudad y espacio", "politica": "Política pública", "metodos": "Econometría e identificación"},
        q="Pregunta", of="de", level="Nivel", idk="No lo sé todavía", confirm="Siguiente", finish="Ver mi tablero",
        right="Correcto.", wrong="No es la respuesta.", idk_v="Sin respuesta: aquí está la discusión.", sol="Solución discutida",
        why_not="Por qué no las otras", bridge="En otros campos", study="Para estudiarlo", slides="diapositivas", lab="laboratorio", annex="anexo matemático",
        dash="Tu tablero", placed="Tu nivel de entrada", ladder="Aciertos por nivel", by_dim="Fortalezas por dimensión", units_h="Mapa de unidades",
        u_dom="Dominada en el examen", u_ref="Por reforzar", u_na="Sin evaluar", u_star="Prioridad para tu perfil",
        route="Tu ruta de estudio", route_lead="Ordenada por fases. Cada fase dice qué estudiar, por qué y con qué recursos.",
        how="Cómo estudiar este curso", review="Repasa las 20 discusiones", your="Tu respuesta", correct_is="Respuesta correcta",
        print="Imprimir mi ruta", again="Repetir el examen", weeks="semanas", hours_unit="h por semana", est="Tiempo estimado",
        practice="Práctica con retroalimentación", tutor="Tutor socrático (Copilot)", facts_page="Hechos empíricos", book="Libro del curso",
        tutor_url=REPO + "TUTOR.md", book_url="libro/Lecciones_de_Economia_de_la_Vivienda_y_del_Trabajo.pdf", repo_url="https://github.com/Tejedaxyz/Economia-de-La-Vivienda",
        foot="Examen de posicionamiento · CC BY 4.0 · se genera desde <code>evaluacion/posicionamiento.yaml</code>.",
        score="aciertos", none="—", skip="Saltar", keys="Atajos: 1–4 responden, 0 = no lo sé, Enter sigue."),
    "en": dict(
        lang="en", other="../nivel.html", other_lab="ES", other_lang="es", other_title="Versión en español", brand="← Housing&nbsp;MX·LatAm",
        title="Where do I start? · Placement test · Housing Economics MX·LatAm",
        kicker="Placement test", h1="Where should you start this course?",
        lead="Twenty linked questions around one case, from basic to very advanced. At the end you get a dashboard with your level, your strengths by dimension and a study route built for your field and your goal. Every answer is discussed in depth: even when you miss, you learn.",
        facts=["20 questions · about 25 minutes", "4 levels: basic, intermediate, advanced and very advanced", "It does not count toward your grade; your answers stay in your browser"],
        setup="Before you start", profile_q="Which field do you come from?", goal_q="What do you want to achieve?", hours_q="Hours per week you can give it",
        profiles={"economia": "Economics", "finanzas": "Finance and real estate", "urbanismo": "Urban planning and architecture", "politica": "Public policy", "datos": "Data science and AI", "otro": "Another field"},
        goals={"completo": "Take the whole course", "trabajo": "Apply it at work", "investigacion": "Do research"},
        case_h="The case", start="Start the test", resume="See my last result",
        levels=["Starting point", "Basic", "Intermediate", "Advanced", "Very advanced"],
        dims={"teoria": "Economic theory", "medicion": "Measurement and data", "finanzas": "Finance and mortgages", "espacio": "City and space", "politica": "Public policy", "metodos": "Econometrics and identification"},
        q="Question", of="of", level="Level", idk="I don't know yet", confirm="Next", finish="See my dashboard",
        right="Correct.", wrong="Not the answer.", idk_v="No answer: here is the discussion.", sol="Discussed solution",
        why_not="Why not the others", bridge="In other fields", study="To study it", slides="slides", lab="lab", annex="mathematical appendix",
        dash="Your dashboard", placed="Your entry level", ladder="Correct answers by level", by_dim="Strengths by dimension", units_h="Unit map",
        u_dom="Mastered in the test", u_ref="To reinforce", u_na="Not assessed", u_star="Priority for your profile",
        route="Your study route", route_lead="Organized in phases. Each phase says what to study, why and with which resources.",
        how="How to study this course", review="Review the 20 discussions", your="Your answer", correct_is="Correct answer",
        print="Print my route", again="Retake the test", weeks="weeks", hours_unit="h per week", est="Estimated time",
        practice="Practice with feedback", tutor="Socratic tutor (Copilot)", facts_page="Empirical facts", book="Course book",
        tutor_url=REPO + "TUTOR.md#course-socratic-tutor-github-copilot", book_url="../libro/Lectures_in_Housing_and_Labor_Economics.pdf", repo_url="https://github.com/Tejedaxyz/Economia-de-La-Vivienda",
        foot="Placement test · CC BY 4.0 · generated from <code>evaluacion/posicionamiento.yaml</code>.",
        score="correct", none="—", skip="Skip", keys="Shortcuts: 1–4 answer, 0 = I don't know, Enter continues."),
}

# Reglas de la ruta: fases por nivel de entrada, énfasis por perfil y ajustes por objetivo. Textos en ambos idiomas.
REGLAS = {
    "fases": {
        "0": [
            {"u": ["A1", "A2"], "es": ["Fundamentos", "Empieza por los dos mercados, la medición de precios y el costo de uso. Haz el Laboratorio 0 completo y el anexo de herramientas."], "en": ["Foundations", "Start with the two markets, price measurement and the user cost. Do Lab 0 in full and the tools section of the appendix."], "anexo": "sec-herramientas"},
            {"u": ["A3", "A4"], "es": ["La ciudad y la oferta", "Gradiente de precios, equilibrio espacial y por qué la oferta responde poco."], "en": ["The city and supply", "Price gradient, spatial equilibrium and why supply responds little."]},
            {"u": ["B1", "B3", "B4"], "es": ["Crédito y política", "Hipotecas, subsidios e informalidad: el corazón del caso mexicano."], "en": ["Credit and policy", "Mortgages, subsidies and informality: the core of the Mexican case."]},
            {"u": ["A5", "A6", "B2", "B5", "B6"], "es": ["Métodos y frontera", "Cuando domines lo anterior: valuación, identificación, ciclo y temas de frontera."], "en": ["Methods and frontier", "Once you master the above: valuation, identification, the cycle and frontier topics."]},
        ],
        "1": [
            {"u": ["A2", "A3"], "es": ["Consolida la base", "Ya manejas las ideas; ahora fórmalas: costo de uso y Alonso–Muth con sus laboratorios."], "en": ["Consolidate the base", "You know the ideas; now formalize them: user cost and Alonso–Muth with their labs."], "anexo": "sec-costo-uso"},
            {"u": ["A4", "A5", "B1"], "es": ["Oferta, valuación y crédito", "Las piezas que conectan precios con decisiones de financiamiento."], "en": ["Supply, valuation and credit", "The pieces linking prices to financing decisions."]},
            {"u": ["A6", "B3", "B4"], "es": ["Identificación y política", "Cómo saber si una política funcionó, y para quién."], "en": ["Identification and policy", "How to know whether a policy worked, and for whom."]},
            {"u": ["B2", "B5", "B6"], "es": ["Macro y frontera", "El ciclo, las plataformas y el mercado de trabajo."], "en": ["Macro and frontier", "The cycle, platforms and the labor market."]},
        ],
        "2": [
            {"u": ["A1", "A2", "A3"], "es": ["Diagnóstico rápido", "Confirma la base en la página de práctica; estudia solo lo que falles."], "en": ["Quick check", "Confirm the base on the practice page; study only what you miss."], "practica": True},
            {"u": ["A5", "A6"], "es": ["Métodos", "Valuación automática, econometría espacial e identificación causal, con laboratorios."], "en": ["Methods", "Automated valuation, spatial econometrics and causal identification, with labs."], "anexo": "sec-causal"},
            {"u": ["B1", "B2", "B3", "B4"], "es": ["Crédito, ciclo y política", "Aplica los métodos a hipotecas, política monetaria, subsidios e informalidad."], "en": ["Credit, cycle and policy", "Apply the methods to mortgages, monetary policy, subsidies and informality."]},
            {"u": ["B5", "B6"], "es": ["Frontera y proyecto final", "Temas abiertos y un proyecto con datos reales congelados y su ficha de medición."], "en": ["Frontier and final project", "Open topics and a project with frozen real data and its measurement sheet."]},
        ],
        "3": [
            {"u": ["A6", "B2"], "es": ["Identificación seria", "Diferencias en diferencias con anticipación, proyecciones locales y choques identificados."], "en": ["Serious identification", "Difference-in-differences with anticipation, local projections and identified shocks."], "anexo": "sec-series"},
            {"u": ["B3", "B4", "B5", "B6"], "es": ["Política y frontera con datos reales", "Laboratorios con datos congelados; compara tus resultados con la literatura."], "en": ["Policy and frontier with real data", "Labs with frozen data; compare your results with the literature."]},
            {"u": [], "es": ["Proyecto de replicación", "Replica un artículo sobre vivienda en México o la región con un paquete reproducible, y cierra con un resumen de política."], "en": ["Replication project", "Replicate a paper on housing in Mexico or the region with a reproducible package, and close with a policy brief."], "repo": True},
        ],
        "4": [
            {"u": ["B2", "B5", "B6"], "es": ["Frontera de investigación", "Condiciones de crédito, modelos de búsqueda con vivienda y modelos espaciales cuantitativos."], "en": ["Research frontier", "Credit conditions, search models with housing and quantitative spatial models."], "anexo": "sec-busqueda", "libro": True},
            {"u": ["A6"], "es": ["Equilibrio general espacial", "Del efecto local al agregado: cuándo falla la no interferencia y cómo se modela el contrafactual."], "en": ["Spatial general equilibrium", "From local to aggregate effects: when no-interference fails and how the counterfactual is modeled."], "anexo": "sec-espacial"},
            {"u": [], "es": ["Contribuye al curso", "Propón un laboratorio o un caso, revisa reactivos o actúa como par del tutor: enseñar es la forma más alta de dominio."], "en": ["Contribute to the course", "Propose a lab or a case, review items or act as a peer to the tutor: teaching is the highest form of mastery."], "repo": True},
        ],
    },
    "perfil": {
        "economia": {"u": ["A2", "A6", "B2"], "es": "Usa el anexo matemático como columna vertebral y sigue el marco de Macroeconomía Avanzada en B2.", "en": "Use the mathematical appendix as the backbone and follow the Advanced Macroeconomics framework in B2."},
        "finanzas": {"u": ["A2", "B1", "A5"], "es": "Costo de uso, hipotecas y valuación automática son tu núcleo; apóyate en los hechos empíricos de crédito.", "en": "User cost, mortgages and automated valuation are your core; lean on the empirical facts on credit."},
        "urbanismo": {"u": ["A3", "A4", "B4"], "es": "Gradiente, oferta y suelo ejidal: estudia los laboratorios con mapas y celdas H3.", "en": "Gradient, supply and ejido land: study the labs with maps and H3 cells."},
        "politica": {"u": ["B3", "B4", "A6"], "es": "Subsidios, informalidad e identificación causal: lo que necesitas para evaluar programas.", "en": "Subsidies, informality and causal identification: what you need to evaluate programs."},
        "datos": {"u": ["A5", "A6", "A1"], "es": "Valuación automática, validación espacial y medición: aquí tu caja de herramientas rinde más, si declaras la ficha de cada dato.", "en": "Automated valuation, spatial validation and measurement: your toolbox pays off most here, if you declare each datum's sheet."},
        "otro": {"u": ["A1", "A2", "A3"], "es": "Empieza por las tres primeras unidades: son el lenguaje común del resto del curso.", "en": "Start with the first three units: they are the common language of the rest of the course."},
    },
    "metodo": {
        "es": ["Practica recordando, no releyendo: responde antes de mirar la solución.", "Haz cada laboratorio después de sus diapositivas y usa las celdas «Comprueba tu comprensión».", "Cuando te atores, pregunta al tutor socrático: te guía con preguntas, no con respuestas.", "Antes de usar una cifra, escribe su ficha de medición.", "Vuelve a este examen al final del curso y compara tu tablero."],
        "en": ["Practice by recalling, not rereading: answer before looking at the solution.", "Do each lab after its slides and use the \"Check your understanding\" cells.", "When stuck, ask the Socratic tutor: it guides you with questions, not answers.", "Before using a figure, write its measurement sheet.", "Retake this test at the end of the course and compare your dashboard."],
    },
    "objetivo": {
        "completo": {"es": "Sigue las fases en orden; con tus horas, la ruta completa toma el tiempo estimado.", "en": "Follow the phases in order; with your hours, the full route takes the estimated time."},
        "trabajo": {"es": "Prioriza «Refuerza primero» y las unidades de tu perfil; las demás, cuando las necesites.", "en": "Prioritize \"Reinforce first\" and your profile's units; the rest, when you need them."},
        "investigacion": {"es": "Lee el anexo y el libro en paralelo, y apunta desde ahora a un proyecto de replicación.", "en": "Read the appendix and the book in parallel, and aim for a replication project from now on."},
    },
    "refuerza": {"es": ["Refuerza primero", "Fallaste preguntas de tu nivel o de niveles anteriores en estas unidades: son huecos que conviene cerrar antes de avanzar."], "en": ["Reinforce first", "You missed questions at or below your level in these units: gaps worth closing before moving on."]},
    "horas_por_unidad": 6,
}

PLANTILLA = r"""<!DOCTYPE html>
<html lang="__lang__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__title__</title>
<link rel="alternate" hreflang="es" href="__sitio__nivel.html">
<link rel="alternate" hreflang="en" href="__sitio__en/nivel.html">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#1a1a19);--ink:light-dark(#111110,#eeeeea);--mute:light-dark(#55554f,#a9a9a2);--con:light-dark(#d8d8d4,#2c2c2a);--con2:light-dark(#ececea,#232322);--y:#ffe600;--line:light-dark(#111110,#eeeeea);--rule:light-dark(#c4c4bf,#3d3d3a);--ok:light-dark(#1d6b3a,#7fd39a);--no:light-dark(#9b1c1c,#ff9b9b)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.55 "Hanken Grotesk",system-ui,sans-serif}
h1,h2,h3{line-height:1.08;letter-spacing:-.02em;margin:0;text-wrap:balance}
h2{font-size:clamp(26px,3.2vw,36px);font-weight:800}
h3{font-size:18px;font-weight:800}
a{color:inherit;text-underline-offset:3px}
button,select,input{font:inherit;color:inherit}
:focus-visible{outline:3px solid var(--y);outline-offset:2px}
.in{max-width:1040px;margin:0 auto;padding:0 max(4vw,16px)}
.nav{border-bottom:2px solid var(--line)}
.nav .in{display:flex;align-items:center;gap:16px;padding-top:12px;padding-bottom:12px;max-width:1240px}
.brand{font-weight:800;text-decoration:none;flex:1}
.lang{font-weight:800;border:2px solid var(--line);padding:4px 10px;text-decoration:none;font-size:14px}
.hero{background:var(--con);border-bottom:2px solid var(--line);padding:clamp(28px,4vw,54px) 0}
.kick{display:inline-block;background:var(--y);color:#111;font-weight:800;font-size:13px;letter-spacing:.06em;text-transform:uppercase;padding:2px 8px;border:2px solid #111;margin-bottom:14px}
.hero h1{font-size:clamp(34px,4.8vw,56px);font-weight:800;margin-bottom:14px;max-width:18ch}
.hero p{max-width:66ch;margin:0 0 14px;font-size:17px}
.facts{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}
.facts li{border:2px solid var(--line);background:var(--bg);padding:4px 10px;font-size:14px;font-weight:700}
.note{font-size:14px;color:var(--mute)}
.sec{padding:clamp(24px,3.5vw,40px) 0;border-bottom:1px solid var(--rule)}
.grid2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(18px,3vw,36px)}
.q-h{font-size:14px;color:var(--mute);margin:0 0 8px;font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}
.chip{min-height:44px;padding:0 14px;border:2px solid var(--line);background:var(--bg);cursor:pointer;font-weight:700;font-size:15px}
.chip[aria-pressed=true]{background:var(--ink);color:var(--bg)}
.rng{display:flex;align-items:center;gap:12px}
.rng input{flex:1;accent-color:var(--ink);height:28px}
.rng output{font-weight:800;min-width:6.5em;font-variant-numeric:tabular-nums}
.case{border:2px solid var(--line);background:var(--con2);padding:16px 18px}
.case p{margin:8px 0 0}
.act{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:20px}
.btn{min-height:48px;padding:0 20px;border:2px solid var(--line);background:var(--bg);cursor:pointer;font-weight:800;text-decoration:none;display:inline-flex;align-items:center}
.btn.p{background:var(--ink);color:var(--bg)}
.btn.y{background:var(--y);color:#111;border-color:#111}
.seg{display:grid;grid-template-columns:repeat(20,minmax(0,1fr));gap:3px;margin:18px 0 12px}
.seg i{height:10px;border:1.5px solid var(--line);background:var(--bg)}
.seg i.ok{background:var(--ink)}.seg i.no{background:repeating-linear-gradient(135deg,var(--ink) 0 2px,transparent 2px 5px)}.seg i.cur{background:var(--y);border-color:#111}
.seg i.l2{margin-left:0}
.lvl{display:flex;gap:6px;flex-wrap:wrap;font-size:13px;color:var(--mute);margin-bottom:6px}
.lvl b{color:var(--ink)}
.card{border:2px solid var(--line);margin:8px 0 24px;background:var(--bg)}
.card .top{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;padding:10px 16px;border-bottom:2px solid var(--line);background:var(--con2);font-size:14px}
.badge{font-weight:800;border:1.5px solid var(--line);padding:0 7px;margin-right:6px;background:var(--bg)}
.badge.n1{background:var(--bg)}.badge.n2{background:var(--con)}.badge.n3{background:var(--ink);color:var(--bg)}.badge.n4{background:var(--y);color:#111;border-color:#111}
.ctx{padding:14px 16px;border-bottom:1px solid var(--rule);font-size:15.5px;background:light-dark(#fafaf8,#1f1f1e)}
.ctx b{font-size:12.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);display:block;margin-bottom:2px}
.qq{padding:16px 16px 4px}
.qq h2{font-size:clamp(19px,2.2vw,23px);font-weight:700;line-height:1.3}
.ops{display:grid;gap:10px;padding:12px 16px 4px;margin:0;list-style:none}
.op{display:grid;grid-template-columns:2em minmax(0,1fr);gap:10px;align-items:start;width:100%;text-align:left;border:2px solid var(--line);background:var(--bg);padding:12px;cursor:pointer;font-size:16px;line-height:1.4}
.op .k{font-weight:800;border:1.5px solid var(--line);text-align:center;line-height:1.5}
.op:hover:not(:disabled){background:var(--con2)}
.op:disabled{cursor:default}
.op.ok{border-color:var(--ok);box-shadow:inset 6px 0 0 var(--ok)}.op.no{border-color:var(--no);box-shadow:inset 6px 0 0 var(--no)}.op.dim{opacity:.55}
.idk{margin:6px 16px 16px;background:none;border:0;text-decoration:underline;cursor:pointer;color:var(--mute);min-height:40px;padding:0}
.fb{border-top:2px solid var(--line);padding:16px;display:grid;gap:12px}
.fb .v{font-weight:800;font-size:18px;margin:0}
.fb .v.ok{color:var(--ok)}.fb .v.no{color:var(--no)}
.fb h3{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);margin-bottom:4px}
.fb p{margin:0}
.fb ul{margin:0;padding-left:20px}
.bridge{background:var(--y);color:#111;border:2px solid #111;padding:10px 12px}
.bridge h3{color:#111}
.links{display:flex;flex-wrap:wrap;gap:8px}
.links a{border:1.5px solid var(--line);padding:3px 9px;font-size:14px;font-weight:700;text-decoration:none}
.links a:hover{background:var(--con2)}
.nx{display:flex;justify-content:flex-end;padding:0 16px 16px}
.dash-h{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(18px,3vw,36px);align-items:end}
.place{border:2px solid var(--line);background:var(--y);color:#111;padding:18px;border-color:#111}
.place small{display:block;font-weight:700;text-transform:uppercase;letter-spacing:.05em;font-size:13px}
.place strong{display:block;font-size:clamp(36px,5vw,58px);font-weight:800;line-height:1}
.place span{display:block;margin-top:6px;font-size:15px}
.ladder{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;border:2px solid var(--line)}
.ladder div{padding:10px;border-right:2px solid var(--line);display:flex;flex-direction:column;justify-content:flex-end;min-height:120px;position:relative}
.ladder div:last-child{border-right:0}
.ladder i{position:absolute;left:0;right:0;bottom:0;background:var(--con)}
.ladder div.reach i{background:var(--ink)}
.ladder b,.ladder span{position:relative;z-index:1}
.ladder div.reach b,.ladder div.reach span{color:var(--bg)}
.ladder b{font-size:22px;font-weight:800;font-variant-numeric:tabular-nums}
.ladder span{font-size:13px}
.bars{display:grid;gap:9px}
.bar{display:grid;grid-template-columns:minmax(0,13em) minmax(0,1fr) 4.2em;gap:10px;align-items:center;font-size:15px}
.bar .t{height:18px;border:2px solid var(--line);background:var(--bg)}
.bar .t i{display:block;height:100%;background:var(--ink)}
.bar em{font-style:normal;text-align:right;font-weight:800;font-variant-numeric:tabular-nums}
.umap{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px}
.ut{border:2px solid var(--line);padding:8px;min-height:86px;display:flex;flex-direction:column;justify-content:space-between;text-decoration:none;position:relative}
.ut b{font-size:18px;font-weight:800}
.ut span{font-size:12.5px;line-height:1.25}
.ut.dom{background:var(--ink);color:var(--bg)}
.ut.ref{background:repeating-linear-gradient(135deg,var(--con) 0 6px,var(--bg) 6px 12px)}
.ut.na{background:var(--bg);color:var(--mute)}
.ut .st{position:absolute;top:6px;right:6px;background:var(--y);color:#111;border:1.5px solid #111;font-size:12px;font-weight:800;padding:0 5px}
.leg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13.5px;margin-top:10px}
.leg span::before{content:"";display:inline-block;width:14px;height:14px;border:1.5px solid var(--line);margin-right:6px;vertical-align:-2px}
.leg .d::before{background:var(--ink)}.leg .r::before{background:repeating-linear-gradient(135deg,var(--con) 0 3px,var(--bg) 3px 6px)}.leg .n::before{background:var(--bg)}.leg .s::before{background:var(--y);border-color:#111}
.route{list-style:none;margin:0;padding:0;display:grid;gap:12px;counter-reset:f}
.route li{border:2px solid var(--line);padding:14px 16px;display:grid;grid-template-columns:3em minmax(0,1fr);gap:12px;counter-increment:f}
.route li::before{content:counter(f);font-size:30px;font-weight:800;line-height:1}
.route li.ref{background:var(--con2);border-style:dashed;counter-increment:none}
.route li.ref::before{content:"!";}
.route h3{margin-bottom:4px}
.route p{margin:0 0 8px}
.tips{margin:0;padding-left:22px}
.tips li{margin:4px 0}
.box{border:2px solid var(--line);padding:16px}
.est{display:flex;flex-wrap:wrap;gap:20px;margin:10px 0 0}
.est div{border-top:2px solid var(--line);padding-top:6px;min-width:9em}
.est b{display:block;font-size:26px;font-weight:800}
details.rv{border:2px solid var(--line);margin:8px 0}
details.rv summary{cursor:pointer;padding:12px 14px;display:flex;gap:10px;align-items:center;min-height:48px}
details.rv summary .m{font-weight:800;width:1.6em;text-align:center}
details.rv .body{padding:0 14px 14px;display:grid;gap:8px}
details.rv .body p{margin:0}
footer{border-top:2px solid var(--line);padding:18px 0 28px}
[hidden]{display:none!important}
@media(max-width:760px){.grid2,.dash-h{grid-template-columns:minmax(0,1fr)}.umap{grid-template-columns:repeat(3,minmax(0,1fr))}.bar{grid-template-columns:minmax(0,9em) minmax(0,1fr) 3.6em}}
@media(max-width:420px){.ladder div{min-height:96px;padding:6px}.ladder b{font-size:18px}}
@media print{.nav,.hero,#setup,#exam,.act,.no-print,footer{display:none!important}body{font-size:12pt}.sec{border:0;padding:8px 0}.ut,.route li,.box,.place,.ladder{break-inside:avoid}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style>
</head>
<body>
<nav class="nav"><div class="in"><a class="brand" href="./">__brand__</a><a class="lang" href="__other__" hreflang="__other_lang__" lang="__other_lang__" title="__other_title__">__other_lab__</a></div></nav>
<header class="hero" id="hero"><div class="in">
<span class="kick">__kicker__</span>
<h1>__h1__</h1>
<p>__lead__</p>
<ul class="facts" id="facts"></ul>
</div></header>
<main class="in">
<section class="sec" id="setup">
<h2 style="margin-bottom:18px">__setup__</h2>
<div class="grid2">
<div>
<p class="q-h" id="pq">__profile_q__</p><div class="chips" role="group" aria-labelledby="pq" id="prof"></div>
<p class="q-h" id="gq">__goal_q__</p><div class="chips" role="group" aria-labelledby="gq" id="goal"></div>
<p class="q-h"><label for="hrs">__hours_q__</label></p><div class="rng"><input type="range" id="hrs" min="2" max="15" step="1" value="5"><output id="hrso" for="hrs"></output></div>
</div>
<div class="case"><h3>__case_h__</h3><p id="caso"></p></div>
</div>
<div class="act"><button class="btn p" id="go" type="button">__start__</button><button class="btn" id="last" type="button" hidden>__resume__</button><span class="note">__keys__</span></div>
</section>
<section id="exam" hidden aria-live="polite"></section>
<section id="dash" hidden></section>
</main>
<footer><div class="in note">__foot__</div></footer>
<script>
const D=__datos__;
const T=__txt__;
const R=__reglas__;
{
const $=id=>document.getElementById(id);
const ev=(n,t)=>{try{window.vivEvento&&window.vivEvento(n,t)}catch(e){}};  // métricas anónimas: sitio/medios/analitica.js
const SLUG=['inicial','basico','intermedio','avanzado','muy-avanzado'];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const KEY='vivienda-nivel-v1';
let st={perfil:'otro',objetivo:'completo',horas:5,resp:{}};
let saved=null;try{saved=JSON.parse(localStorage.getItem(KEY)||'null')}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}};
$('facts').innerHTML=T.facts.map(f=>`<li>${esc(f)}</li>`).join('');
$('caso').textContent=D.caso;
function chips(id,opts,key){const el=$(id);el.innerHTML=Object.entries(opts).map(([k,v])=>`<button type="button" class="chip" data-k="${k}" aria-pressed="${st[key]===k}">${esc(v)}</button>`).join('');
 el.onclick=e=>{const b=e.target.closest('button');if(!b)return;st[key]=b.dataset.k;el.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b))}}
chips('prof',T.profiles,'perfil');chips('goal',T.goals,'objetivo');
const hrs=$('hrs');const ho=()=>{$('hrso').textContent=hrs.value+' '+T.hours_unit;st.horas=+hrs.value};hrs.oninput=ho;ho();
if(saved&&saved.resp&&Object.keys(saved.resp).length===D.items.length){$('last').hidden=false;$('last').onclick=()=>{st=saved;dashboard()}}
let k=0;
const shuffle=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
$('go').onclick=()=>{st.resp={};st.orden={};D.items.forEach(it=>st.orden[it.id]=shuffle([0,1,2,3]));k=0;$('hero').hidden=true;$('setup').hidden=true;$('dash').hidden=true;$('exam').hidden=false;show();
 ev('nivel/inicio');ev('nivel/perfil/'+st.perfil);ev('nivel/objetivo/'+st.objetivo)};
const lv=n=>T.levels[n];
function seg(){return `<div class="seg" aria-hidden="true">${D.items.map((it,i)=>{const r=st.resp[it.id];return `<i class="${i===k?'cur':r===undefined?'':(r>=0&&it.ops[r].ok?'ok':'no')}"></i>`}).join('')}</div>`}
function links(it){
 const u=it.u.map(x=>`<a href="diapositivas/${x}/${x}.html">${x} · ${esc(T.slides)}</a><a href="${D.unidades[x].lab}">${x} · ${esc(T.lab)}</a>`).join('');
 return `<div class="links">${u}${it.anexo?`<a href="documentos/anexo-matematico.html#${it.anexo}">${esc(T.annex)}</a>`:''}</div>`}
function show(){
 const it=D.items[k];if((k+1)%5===0)ev('nivel/avance/'+String(k+1).padStart(2,'0'));
 $('exam').innerHTML=`${seg()}<div class="lvl">${[1,2,3,4].map(n=>n===it.n?`<b>${esc(lv(n))}</b>`:esc(lv(n))).join(' · ')}</div>
 <article class="card"><div class="top"><span><span class="badge n${it.n}">${esc(T.level)} ${it.n} · ${esc(lv(it.n))}</span>${esc(T.q)} ${k+1} ${esc(T.of)} ${D.items.length}</span><span>${it.u.join(' · ')}</span></div>
 <div class="ctx"><b>${esc(T.case_h)}</b>${esc(it.ctx)}</div>
 <div class="qq"><h2>${esc(it.q)}</h2></div>
 <ul class="ops">${(st.orden&&st.orden[it.id]||[0,1,2,3]).map((j,pos)=>`<li><button type="button" class="op" data-j="${j}"><span class="k">${pos+1}</span><span>${esc(it.ops[j].t)}</span></button></li>`).join('')}</ul>
 <button type="button" class="idk" id="idk">${esc(T.idk)}</button><div id="fb"></div></article>`;
 $('exam').querySelectorAll('.op').forEach(b=>b.onclick=()=>answer(+b.dataset.j));$('idk').onclick=()=>answer(-1);
 $('exam').scrollIntoView({block:'start'});const f=$('exam').querySelector('.op');if(f)f.focus({preventScroll:true});
}
function answer(j){
 const it=D.items[k];if(st.resp[it.id]!==undefined)return;st.resp[it.id]=j;save();
 const ok=j>=0&&it.ops[j].ok;if(j<0)ev('nivel/nose/'+it.id);else if(!ok)ev('nivel/fallo/'+it.id);
 $('exam').querySelectorAll('.op').forEach(b=>{const i=+b.dataset.j;b.disabled=true;b.classList.add(it.ops[i].ok?'ok':(i===j?'no':'dim'))});$('idk').hidden=true;
 const otras=it.ops.filter(o=>!o.ok).map(o=>`<li><b>${esc(o.t)}.</b> ${esc(o.nota)}</li>`).join('');
 $('fb').innerHTML=`<div class="fb"><p class="v ${ok?'ok':'no'}">${esc(j<0?T.idk_v:ok?T.right:T.wrong)}</p>
 ${j>=0&&!ok?`<p>${esc(it.ops[j].nota)}</p>`:''}
 <div><h3>${esc(T.sol)}</h3><p>${esc(it.disc)}</p></div>
 <div><h3>${esc(T.why_not)}</h3><ul>${otras}</ul></div>
 <div class="bridge"><h3>${esc(T.bridge)}</h3><p>${esc(it.puente)}</p></div>
 <div><h3>${esc(T.study)}</h3>${links(it)}</div></div>
 <div class="nx"><button type="button" class="btn y" id="nx">${esc(k+1<D.items.length?T.confirm:T.finish)}</button></div>`;
 $('nx').onclick=()=>{k++;if(k<D.items.length)show();else{dashboard();ev('nivel/fin/'+SLUG[calc().nivel])}};$('nx').focus({preventScroll:true});
 $('exam').querySelector('.seg').outerHTML=seg();
}
function calc(){
 const okq=it=>{const r=st.resp[it.id];return r!==undefined&&r>=0&&it.ops[r].ok};
 const porN=[0,0,0,0,0],totN=[0,0,0,0,0];D.items.forEach(it=>{totN[it.n]++;if(okq(it))porN[it.n]++});
 let nivel=0;for(let n=1;n<=4;n++){if(porN[n]>=Math.ceil(totN[n]*0.6))nivel=n;else break}
 const dim={};Object.keys(T.dims).forEach(d=>dim[d]=[0,0]);D.items.forEach(it=>it.dim.forEach(d=>{dim[d][1]++;if(okq(it))dim[d][0]++}));
 const uni={};Object.keys(D.unidades).forEach(u=>uni[u]={ok:0,tot:0,gap:false});
 D.items.forEach(it=>it.u.forEach(u=>{uni[u].tot++;if(okq(it))uni[u].ok++;else if(it.n<=Math.max(1,nivel))uni[u].gap=true}));
 return {porN,totN,nivel,dim,uni,okq};
}
function dashboard(){
 const c=calc();$('hero').hidden=true;$('setup').hidden=true;$('exam').hidden=true;const d=$('dash');d.hidden=false;
 const perf=R.perfil[st.perfil],star=new Set(perf.u);
 const ust=u=>c.uni[u].tot===0?'na':(c.uni[u].ok===c.uni[u].tot?'dom':'ref');
 const fases=R.fases[String(c.nivel)];
 const gaps=Object.keys(c.uni).filter(u=>c.uni[u].gap);
 const L=T.lang;
 const res=(f)=>{const a=[];
  f.u.forEach(u=>{a.push(`<a href="diapositivas/${u}/${u}.html">${u} · ${esc(D.unidades[u].t)}</a>`,`<a href="${D.unidades[u].lab}">${esc(T.lab)} ${u}</a>`)});
  if(f.anexo)a.push(`<a href="documentos/anexo-matematico.html#${f.anexo}">${esc(T.annex)}</a>`);
  if(f.practica)a.push(`<a href="practica.html">${esc(T.practice)}</a>`);
  if(f.libro)a.push(`<a href="${T.book_url}">${esc(T.book)}</a>`);
  if(f.repo)a.push(`<a href="${T.repo_url}">GitHub</a>`);
  return `<div class="links">${a.join('')}</div>`};
 let ruta='';
 if(gaps.length){const g=R.refuerza[L];ruta+=`<li class="ref"><div><h3>${esc(g[0])}</h3><p>${esc(g[1])}</p>${res({u:gaps,practica:true})}</div></li>`}
 ruta+=fases.map(f=>`<li><div><h3>${esc(f[L][0])}</h3><p>${esc(f[L][1])}</p>${res(f)}</div></li>`).join('');
 const unidadesRuta=new Set([...gaps,...fases.flatMap(f=>f.u)]);
 const horas=unidadesRuta.size*R.horas_por_unidad+(fases.some(f=>f.repo)?20:0);
 const semanas=Math.max(1,Math.ceil(horas/st.horas));
 const pct=(a,b)=>b?Math.round(100*a/b):0;
 d.innerHTML=`<section class="sec"><div class="dash-h">
  <div><h2>${esc(T.dash)}</h2><p class="note" style="margin:6px 0 0">${esc(T.profiles[st.perfil])} · ${esc(T.goals[st.objetivo])} · ${st.horas} ${esc(T.hours_unit)}</p></div>
  <div class="place"><small>${esc(T.placed)}</small><strong>${esc(lv(c.nivel))}</strong><span>${c.porN.reduce((a,b)=>a+b,0)} / ${D.items.length} ${esc(T.score)}</span></div></div></section>
 <section class="sec"><div class="grid2">
  <div><h3 style="margin-bottom:10px">${esc(T.ladder)}</h3><div class="ladder">${[1,2,3,4].map(n=>`<div class="${n<=c.nivel?'reach':''}"><i style="height:${pct(c.porN[n],c.totN[n])}%"></i><b>${c.porN[n]}/${c.totN[n]}</b><span>${esc(lv(n))}</span></div>`).join('')}</div></div>
  <div><h3 style="margin-bottom:10px">${esc(T.by_dim)}</h3><div class="bars">${Object.entries(c.dim).map(([k2,[a,b]])=>`<div class="bar"><span>${esc(T.dims[k2])}</span><span class="t"><i style="width:${pct(a,b)}%"></i></span><em>${a}/${b}</em></div>`).join('')}</div></div>
 </div></section>
 <section class="sec"><h3 style="margin-bottom:10px">${esc(T.units_h)}</h3>
  <div class="umap">${Object.keys(D.unidades).map(u=>`<a class="ut ${ust(u)}" href="diapositivas/${u}/${u}.html">${star.has(u)?'<span class="st">★</span>':''}<b>${u}</b><span>${esc(D.unidades[u].t)}</span></a>`).join('')}</div>
  <div class="leg"><span class="d">${esc(T.u_dom)}</span><span class="r">${esc(T.u_ref)}</span><span class="n">${esc(T.u_na)}</span><span class="s">★ ${esc(T.u_star)}</span></div>
  <p style="margin:12px 0 0">${esc(perf[L])}</p></section>
 <section class="sec"><h2>${esc(T.route)}</h2><p class="note" style="margin:6px 0 16px">${esc(T.route_lead)} ${esc(R.objetivo[st.objetivo][L])}</p>
  <ol class="route">${ruta}</ol>
  <div class="est"><div><span class="note">${esc(T.est)}</span><b>${semanas} ${esc(T.weeks)}</b></div><div><span class="note">≈</span><b>${horas} h</b></div></div></section>
 <section class="sec"><div class="grid2"><div class="box"><h3 style="margin-bottom:8px">${esc(T.how)}</h3><ol class="tips">${R.metodo[L].map(x=>`<li>${esc(x)}</li>`).join('')}</ol></div>
  <div class="box"><div class="links" style="flex-direction:column;align-items:flex-start"><a href="practica.html">${esc(T.practice)}</a><a href="${T.tutor_url}">${esc(T.tutor)}</a><a href="hechos.html">${esc(T.facts_page)}</a><a href="${T.book_url}">${esc(T.book)}</a><a href="documentos/anexo-matematico.html">${esc(T.annex)}</a></div></div></div></section>
 <section class="sec"><h2 style="margin-bottom:12px">${esc(T.review)}</h2>${D.items.map(it=>{const r=st.resp[it.id];const ok=c.okq(it);const cor=it.ops.find(o=>o.ok);
  return `<details class="rv"><summary><span class="m">${ok?'✓':r===-1?'·':'✗'}</span><span class="badge n${it.n}">${it.n}</span><span>${esc(it.q)}</span></summary><div class="body">
  <p class="note">${esc(it.ctx)}</p><p><b>${esc(T.your)}:</b> ${r===undefined||r<0?esc(T.idk):esc(it.ops[r].t)}</p><p><b>${esc(T.correct_is)}:</b> ${esc(cor.t)}</p><p>${esc(it.disc)}</p>${links(it)}</div></details>`}).join('')}</section>
 <div class="act no-print" style="margin-bottom:24px"><button class="btn y" type="button" id="pr">${esc(T.print)}</button><button class="btn" type="button" id="ag">${esc(T.again)}</button></div>`;
 $('pr').onclick=()=>{ev('nivel/imprimir');window.print()};
 $('ag').onclick=()=>{d.hidden=true;$('hero').hidden=false;$('setup').hidden=false;window.scrollTo(0,0)};
 d.scrollIntoView({block:'start'});
}
document.addEventListener('keydown',e=>{
 if($('exam').hidden||e.altKey||e.ctrlKey||e.metaKey||/INPUT|SELECT/.test(e.target.tagName))return;
 const it=D.items[k];if(!it||st.resp[it.id]!==undefined)return;
 if(/^[1-4]$/.test(e.key)){const b=$('exam').querySelectorAll('.op')[+e.key-1];if(b)b.click()}
 if(e.key==='0')answer(-1);
});
}
</script>
</body>
</html>
"""


def pagina(d: dict, L: str) -> str:
    t = TXT[L]
    s = PLANTILLA
    for k, v in t.items():
        if isinstance(v, str):
            s = s.replace(f"__{k}__", v)
    s = s.replace("__sitio__", SITIO)
    for nombre, obj in (("__datos__", datos(d, L)), ("__txt__", t), ("__reglas__", REGLAS)):
        s = s.replace(nombre, json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--solo-validar", action="store_true")
    a = ap.parse_args(argv)
    d = cargar()
    p = validar(d)
    if p:
        print("\n".join(p), file=sys.stderr)
        return 1
    print(f"Examen de posicionamiento válido: {len(d['reactivos'])} reactivos")
    if not a.solo_validar:
        (RAIZ / "sitio/nivel.html").write_text(pagina(d, "es"), encoding="utf-8")
        (RAIZ / "en/nivel.html").write_text(pagina(d, "en"), encoding="utf-8")
        print("Escrito: sitio/nivel.html, en/nivel.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
