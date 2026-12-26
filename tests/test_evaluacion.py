"""Banco de práctica, páginas generadas, exportación a Canvas, análisis del inventario y autoevaluación."""
import collections
import io
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "evaluacion"))
import construir as C  # noqa: E402
import analizar_inventario as A  # noqa: E402

from vivienda.autoevaluacion import comprobar  # noqa: E402
from vivienda.costo_uso import Supuestos  # noqa: E402


@pytest.fixture(scope="module")
def banco():
    obj, err, anc = C.cargar_catalogos()
    return C.cargar_banco(), obj, err, anc


def test_banco_valido_y_completo(banco):
    items, obj, err, anc = banco
    assert C.validar(items, obj, err, anc) == []
    por_unidad = collections.Counter(i["unidad"] for i in items)
    assert all(por_unidad[u] >= 15 for u in C.UNIDADES)
    por_obj = collections.Counter(i["objetivo"] for i in items)
    assert all(por_obj[o] >= 2 for o in obj), "cada objetivo necesita al menos dos reactivos"


def test_errores_conceptuales_usados(banco):
    items, _, err, _ = banco
    usados = {o["error"] for i in items for o in i["opciones"] if not o.get("correcta")}
    assert usados <= set(err)
    assert len(usados) >= 0.85 * len(err), f"códigos sin usar: {sorted(set(err) - usados)}"


def test_validar_detecta_problemas(banco):
    items, obj, err, anc = banco
    malo = {**items[0], "id": items[1]["id"], "opciones": items[0]["opciones"][:3]}
    p = C.validar([items[1], malo], obj, err, anc)
    assert any("repetido" in x for x in p) and any("4 opciones" in x for x in p)


def test_paginas_al_dia(banco):
    items, obj, err, anc = banco
    for L, ruta in (("es", "sitio/practica.html"), ("en", "en/practica.html")):
        assert (RAIZ / ruta).read_text(encoding="utf-8") == C.pagina(items, obj, err, anc, L), \
            f"{ruta} no está al día: corre python evaluacion/construir.py"


def test_enlaces_del_sitio(banco):
    es = (RAIZ / "sitio/practica.html").read_text(encoding="utf-8")
    en = (RAIZ / "en/practica.html").read_text(encoding="utf-8")
    assert 'href="en/practica.html"' in es and 'href="../practica.html"' in en and '<html lang="en">' in en
    for f in ("sitio/index.html", "en/index.html"):
        assert 'href="practica.html"' in (RAIZ / f).read_text(encoding="utf-8"), f
    wf = (RAIZ / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    assert "sitio/practica.html" in wf and "en/practica.html" in wf


def test_orden_de_entrega_sin_sesgo(banco):
    items = banco[0]
    pos = collections.Counter([bool(o.get("correcta")) for o in C.orden_entrega(i)["opciones"]].index(True) for i in items)
    assert len(pos) == 4 and max(pos.values()) - min(pos.values()) <= 3
    it = items[0]
    assert C.orden_entrega(it) == C.orden_entrega(it)                  # determinista
    assert sorted(o["es"] for o in C.orden_entrega(it)["opciones"]) == sorted(o["es"] for o in it["opciones"])


def test_qti_valido(banco, tmp_path):
    items = [i for i in banco[0] if i["unidad"] == "A1"]
    z = zipfile.ZipFile(C.qti_zip(items, "Prueba", tmp_path / "p.zip", "es"))
    assert "imsmanifest.xml" in z.namelist()
    xml = [n for n in z.namelist() if n.endswith(".xml") and n != "imsmanifest.xml"][0]
    raiz = ET.fromstring(z.read(xml))
    assert sum(e.tag.endswith("}item") for e in raiz.iter()) == len(items)
    assert sum(e.tag.endswith("}itemfeedback") for e in raiz.iter()) == 4 * len(items)


def _inventario_falso():
    obj = ["A1.1", "A1.2", "A2.1", "A3.1"]
    return [{"id": f"INV-{k + 1:02d}", "objetivo": obj[k % 4],
             "enunciado": {"es": f"P{k}", "en": f"Q{k}"},
             "opciones": [{"es": "bien", "en": "right", "correcta": True},
                          {"es": "mal1", "en": "w1", "error": "EC-RENTA-UC"},
                          {"es": "mal2", "en": "w2", "error": "EC-MORAN"},
                          {"es": "mal3", "en": "w3", "error": "EC-JENSEN"}]} for k in range(8)]


def test_analisis_del_inventario():
    inv = _inventario_falso()
    k = A.clave(inv)
    letra_ok = {i: k[i]["correcta"] for i in k}
    letra_mal = {i: next(L for L, e in k[i]["errores"].items() if e == "EC-RENTA-UC") for i in k}
    antes = pd.DataFrame([{"estudiante": s, **{i: (letra_ok[i] if n < 2 else letra_mal[i]) for n, i in enumerate(k)}} for s in ("a", "b")])
    despues = pd.DataFrame([{"estudiante": s, **{i: (letra_ok[i] if n < 6 else letra_mal[i]) for n, i in enumerate(k)}} for s in ("a", "b", "c")])
    r = A.analizar(inv, antes, despues)
    assert r["n"] == 2                                   # solo quienes hicieron ambas pruebas
    assert r["antes"] == pytest.approx(25) and r["despues"] == pytest.approx(75)
    assert r["g"] == pytest.approx((75 - 25) / 75)
    assert r["errores"]["EC-RENTA-UC"]["antes"] == pytest.approx(6) and r["errores"]["EC-RENTA-UC"]["despues"] == pytest.approx(2)
    assert "Hake" in A.informe(r)


def test_inventario_no_esta_en_el_repositorio():
    for p in RAIZ.rglob("*.yaml"):
        if ".git" in p.parts:
            continue
        assert "INV-01" not in p.read_text(encoding="utf-8", errors="ignore"), f"{p}: el inventario conceptual no debe publicarse"


# ---------------------------------------------------------------- autoevaluación en los laboratorios
def test_comprobar_acierta_y_da_pistas_sin_revelar(capsys):
    s = Supuestos()
    assert comprobar("L0-uc", 0.092, s=s) is True
    assert comprobar("L0-uc", 9.2, s=s) is True                         # también en porcentaje
    assert comprobar("L0-uc", 0.162, s=s) is False
    salida = capsys.readouterr().out
    assert "plusvalía" in salida and "0.092" not in salida and "9.2" not in salida
    assert comprobar("L0-pf", 120_000 / 0.092, s=s, renta=10_000) is True
    assert comprobar("L0-pf", 10_000 / 0.092, s=s, renta=10_000) is False
    assert comprobar("L0-g", 0.102, s=s, precio=2_000_000, renta=10_000) is True
    assert comprobar("L0-g", 0.06, s=s, precio=2_000_000, renta=10_000) is False
    assert comprobar("A1-real", 3.08, nominal=7.0, inflacion=3.8) is True
    assert comprobar("A1-real", 10.8, nominal=7.0, inflacion=3.8) is False
    assert comprobar("A1-perdidas", 11, h=8, p=4) is True
    assert comprobar("A1-perdidas", 12, h=8, p=4) is False
    assert comprobar("A3-semielast", -2.96, coef=-0.03) is True
    assert comprobar("A3-semielast", -0.03, coef=-0.03) is False
    assert comprobar("A3-am", -100, t=6000, q=60) is True
    assert comprobar("A3-am", -6000, t=6000, q=60) is False
    assert comprobar("A3-am", None, t=6000, q=60) is None
    with pytest.raises(KeyError):
        comprobar("no-existe", 1)


def test_laboratorios_traen_comprobaciones():
    import json
    for carpeta in ("labs", "en/labs"):
        for nombre, n in (("lab00_costo_uso.ipynb", 3), ("labA1_indices.ipynb", 2), ("labA3_gradiente.ipynb", 2)):
            nb = json.loads((RAIZ / carpeta / nombre).read_text(encoding="utf-8"))
            texto = "".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
            assert texto.count("comprobar(\"") == n, f"{carpeta}/{nombre}"
            assert all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code"), "notebooks sin salidas"


# ---------------------------------------------------------------- examen de posicionamiento
import construir_nivel as N  # noqa: E402


def test_posicionamiento_valido():
    d = N.cargar()
    assert N.validar(d) == []
    rs = d["reactivos"]
    assert len(rs) <= 20
    assert collections.Counter(r["nivel"] for r in rs) == {1: 5, 2: 5, 3: 5, 4: 5}
    assert {dim for r in rs for dim in r["dimensiones"]} == set(N.DIMENSIONES)      # cubre todas las dimensiones
    assert {u for r in rs for u in r["unidades"]} == set(N.UNIDADES)                # y las doce unidades


def test_posicionamiento_detecta_problemas():
    d = N.cargar()
    malo = {**d, "reactivos": d["reactivos"][::-1] + d["reactivos"][:1]}
    p = N.validar(malo)
    assert any("entre 1 y 20" in x for x in p) and any("básico a muy avanzado" in x for x in p)


def test_posicionamiento_paginas_al_dia_y_enlazadas():
    d = N.cargar()
    for L, ruta in (("es", "sitio/nivel.html"), ("en", "en/nivel.html")):
        assert (RAIZ / ruta).read_text(encoding="utf-8") == N.pagina(d, L), f"{ruta} no está al día"
    for f in ("sitio/index.html", "en/index.html"):
        assert (RAIZ / f).read_text(encoding="utf-8").count('href="nivel.html"') == 2, f
    wf = (RAIZ / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    assert "sitio/nivel.html" in wf and "en/nivel.html" in wf
    for lab in {v[2] for v in N.UNIDADES.values()}:
        assert (RAIZ / "labs" / lab).exists() and (RAIZ / "en/labs" / lab).exists(), lab
    for fase in N.REGLAS["fases"].values():
        assert all(f["es"] and f["en"] and set(f["u"]) <= set(N.UNIDADES) for f in fase)
    assert set(N.REGLAS["perfil"]) == set(N.TXT["es"]["profiles"]) == set(N.TXT["en"]["profiles"])
