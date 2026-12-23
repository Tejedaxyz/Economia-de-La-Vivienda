"""El curso es bilingüe: las figuras cambian de idioma y cada material en español tiene su par en inglés."""
import json
from pathlib import Path

import pytest

from vivienda.graficas import idioma, t

RAIZ = Path(__file__).resolve().parents[1]


def test_idioma_y_t():
    try:
        assert idioma("en") == "en" and t("precio", "price") == "price"
        assert idioma("es") == "es" and t("precio", "price") == "precio"
        with pytest.raises(ValueError):
            idioma("fr")
    finally:
        idioma("es")


@pytest.mark.parametrize("es", sorted((RAIZ / "diapositivas").glob("[AB][0-9]/*.qmd"))
                         + sorted((RAIZ / "documentos").rglob("*.qmd"))
                         + sorted((RAIZ / "labs").glob("lab*.ipynb")), ids=lambda p: p.name)
def test_cada_material_tiene_version_en_ingles(es):
    en = RAIZ / "en" / es.relative_to(RAIZ)
    assert en.exists(), f"falta {en.relative_to(RAIZ)}"
    if es.suffix == ".ipynb":
        a, b = (json.loads(p.read_text(encoding="utf-8")) for p in (es, en))
        assert len(a["cells"]) == len(b["cells"])
        assert [c["cell_type"] for c in a["cells"]] == [c["cell_type"] for c in b["cells"]]
    elif es.parent.parent.name == "diapositivas":
        cuenta = lambda p: p.read_text(encoding="utf-8").count("\n## ")
        assert cuenta(es) == cuenta(en), "distinto número de diapositivas"


def test_sitio_bilingue():
    es = (RAIZ / "sitio/index.html").read_text(encoding="utf-8")
    en = (RAIZ / "en/index.html").read_text(encoding="utf-8")
    assert 'href="en/"' in es and 'href="../"' in en and '<html lang="en">' in en


def test_fact_sheet_bilingue():
    es = (RAIZ / "sitio/hechos.html").read_text(encoding="utf-8")
    en = (RAIZ / "en/hechos.html").read_text(encoding="utf-8")
    assert 'href="en/hechos.html"' in es and 'href="../hechos.html"' in en and '<html lang="en">' in en
    for pag in (es, en):  # mismas secciones y mismas cifras en ambos idiomas
        for sec in ("precios", "tenencia", "credito", "asequibilidad", "deficit", "stock", "hechos", "fuentes"):
            assert f'id="{sec}"' in pag
    assert es.count("{s:'") == en.count("{s:'") == 20
    for idx in ("sitio/index.html", "en/index.html"):
        assert 'href="hechos.html"' in (RAIZ / idx).read_text(encoding="utf-8")
    wf = (RAIZ / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    assert "sitio/hechos.html" in wf and "en/hechos.html" in wf


def test_animacion_del_encabezado():
    for idx, pref in (("sitio/index.html", ""), ("en/index.html", "../")):
        h = (RAIZ / idx).read_text(encoding="utf-8")
        cab = h[h.index("<header"):h.index("</header>")]
        assert f'src="{pref}medios/vinetas.mp4"' in cab and 'id="reelb"' in cab and "muted" in cab
    for f in ("vinetas.mp4", "vinetas-portada.jpg"):
        assert (RAIZ / "sitio/medios" / f).stat().st_size > 10_000
    assert "cp -r sitio/medios _site/medios" in (RAIZ / ".github/workflows/pages.yml").read_text(encoding="utf-8")
