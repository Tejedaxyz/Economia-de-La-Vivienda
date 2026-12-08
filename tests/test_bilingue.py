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
