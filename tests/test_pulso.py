"""Pulso de la disciplina: datos, clasificación de métodos, páginas y publicación semanal."""
from __future__ import annotations

import csv
import importlib.util
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ACT = _modulo("actualizar_pulso", RAIZ / "datos/pulso/actualizar.py")
CON = _modulo("construir_pulso", RAIZ / "sitio/construir_pulso.py")
D = json.loads((RAIZ / "datos/pulso/pulso.json").read_text(encoding="utf-8"))


def test_estructura_y_coherencia():
    oa, b = D["openalex"], D["bis"]
    s = oa["serie"]
    assert s[0]["anio"] == 2000 and len(s) >= 20
    assert all(x["vivienda_econ"] <= x["vivienda"] and x["latam"] <= x["vivienda"] and x["vivienda_econ"] <= x["econ"] for x in s)
    a0, a1 = oa["ventana"]
    assert a1 - a0 == 4 and oa["obras_ventana"] == sum(x["vivienda"] for x in s if a0 <= x["anio"] <= a1)
    assert set(oa["metodos"]) == set(ACT.METODOS) and set(oa["metodos"]) == set(CON.UNIDAD_METODO)
    assert all(m["ahora"] <= oa["obras_ventana"] for m in oa["metodos"].values())
    assert b["n_spp"] >= 40 and b["con_ajuste_calidad"] <= b["n_dpp"] and b["con_descripcion"] <= b["n_dpp"]
    assert not any(e["pais"].startswith("X") for e in b["economias_spp"])      # sin agregados (mundo, zona euro)
    assert not any(t["pais"].startswith("X") for t in b["tabla"])


def test_clasificacion_de_metodos():
    reglas = dict(ACT.CLASES)
    casos = {"Hedonic regression based on all transactions.": "hedonico", "Weighted repeat sales index": "ventas_repetidas",
             "Transaction data, with repeated sales method.": "ventas_repetidas", "SPAR method.": "spar",
             "Quality adjustment by stratification or mixed": "estratificacion", "Mix-adjusted.": "estratificacion",
             "Appraisals.": "tasacion", "Average asking prices weighted by offers": "promedio"}
    for txt, k in casos.items():
        assert re.search(reglas[k], txt.lower()), (txt, k)
    assert not re.search(reglas["hedonico"], "regression and expert judgement")      # «regression» sola no basta


def test_tendencias_foto_fija():
    with (RAIZ / "datos/pulso/tendencias.csv").open(encoding="utf-8") as f:
        filas = list(csv.reader(f))
    assert filas[0][0] == "mes" and len(filas[0]) == 6 and len(filas) == 133
    assert filas[1][0] == "2016-01" and filas[-1][0] == "2026-12"
    for j in range(1, 6):
        v = [int(r[j]) for r in filas[1:]]
        assert max(v) == 100 and min(v) >= 0


def test_paginas_al_dia_y_enlazadas():
    d, tr = CON.cargar()
    for L, ruta in (("es", "sitio/pulso.html"), ("en", "en/pulso.html")):
        html = (RAIZ / ruta).read_text(encoding="utf-8")
        assert html == CON.pagina(d, tr, L), f"{ruta} no está al día: corre python sitio/construir_pulso.py"
        assert html.count('id="fichas"') == 1 and "OpenAlex" in html and "BIS" in html and "Google Trends" in html
    for f in ("sitio/index.html", "en/index.html"):
        assert (RAIZ / f).read_text(encoding="utf-8").count('href="pulso.html"') == 2, f


def test_publicacion_semanal():
    wf = (RAIZ / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    assert "schedule:" in wf and "python datos/pulso/actualizar.py ||" in wf
    assert wf.index("python sitio/construir_pulso.py") < wf.index("sitio/pulso.html sitio/grafo.html _site/") < wf.index("inyectar_analitica.py")
    assert "en/pulso.html en/grafo.html _site/en/" in wf
