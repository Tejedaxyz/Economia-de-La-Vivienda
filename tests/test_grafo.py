"""Grafo de la narrativa: datos, algoritmos de red, páginas y publicación."""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "datos" / "pulso"))


def _modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ACT = _modulo("actualizar_grafo", RAIZ / "datos/grafo/actualizar.py")
CON = _modulo("construir_grafo", RAIZ / "sitio/construir_grafo.py")
D = json.loads((RAIZ / "datos/grafo/grafo.json").read_text(encoding="utf-8"))


def test_datos_coherentes():
    o, s = D["openalex"], D["discursos"]
    assert set(t["id"] for t in o["temas"]) == set(ACT.NARRATIVAS) == set(CON.UNIDAD) == set(CON.NOMBRE["es"]) == set(CON.NOMBRE["en"])
    for t in o["temas"]:
        assert all(n <= tot for n, tot in zip(t["n"], o["totales"])) and t["latam"] <= t["n"][2]
    ids = {x["id"] for x in o["nodos"]}
    assert len(ids) == len(o["nodos"]) and all(a in ids and b in ids and w >= 2 for a, b, w in o["aristas"])
    assert set(s["marcos"]) == set(ACT.MARCOS) == set(CON.MARCO["es"])
    assert all(c <= n for c, n in zip(s["con_vivienda"], s["discursos"]))
    assert all(0 <= v <= 100 for vals in s["marcos"].values() for v in vals)


def test_intermediacion_y_componentes():
    # Camino 0-1-2 más un nodo aislado 3: el centro tiene intermediación 1; hay dos componentes.
    ar = [(0, 1, 1), (1, 2, 1)]
    assert CON.intermediacion(4, ar) == [0.0, 1.0, 0.0, 0.0]
    assert CON.componentes(4, ar) == [[0, 1, 2], [3]]
    p = CON.disposicion(3, ar)
    assert p.shape == (3, 2) and p.min() >= 0 and p.max() <= 1


def test_marcos_detectan_texto():
    casos = {"estabilidad": "macroprudential tools such as loan-to-value limits", "alquiler": "rents rose sharply",
             "digital": "artificial intelligence in mortgage underwriting", "clima": "flood risk to homes"}
    for k, txt in casos.items():
        assert re.search(ACT.MARCOS[k], txt), k
    assert len(re.findall(ACT.VIV_DISCURSO, "housing house prices mortgage real estate residential property")) == 5


def test_paginas_al_dia_y_enlazadas():
    X = CON.preparar(D)
    for L, ruta in (("es", "sitio/grafo.html"), ("en", "en/grafo.html")):
        html = (RAIZ / ruta).read_text(encoding="utf-8")
        assert html == CON.pagina(D, L, X), f"{ruta} no está al día: corre python sitio/construir_grafo.py"
        assert 'id="fichas"' in html and 'id="sc"' in html and 'id="g"' in html
    for f in ("sitio/index.html", "en/index.html"):
        assert (RAIZ / f).read_text(encoding="utf-8").count('href="grafo.html"') == 2, f


def test_publicacion():
    wf = (RAIZ / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    assert "python datos/grafo/actualizar.py ||" in wf and "github.event_name == 'schedule'" in wf
    assert wf.index("python sitio/construir_grafo.py") < wf.index("sitio/grafo.html _site/") < wf.index("inyectar_analitica.py")
    assert "en/grafo.html _site/en/" in wf
