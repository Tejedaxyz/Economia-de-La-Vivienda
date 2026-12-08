"""Estilo de figuras del curso: el mismo de las diapositivas y del sitio.

Blanco, negro, concreto y un solo acento amarillo de obra. Las figuras con datos sintéticos
llevan la marca en el título.

Bilingüe: `estilo(idioma="en")` o `idioma("en")` cambia los textos generados por `titulo` y por
`t("texto en español", "English text")`, que usan las figuras del curso. Por omisión, español.
"""
from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt

TINTA = "#111110"
CONCRETO = "#d8d8d4"
GRIS = "#6b6b66"
AMARILLO = "#ffe600"
SERIES = [TINTA, "#8a8a84", "#b9a400", "#4d4d49"]
_IDIOMA = {"actual": "es"}


def idioma(nuevo: str | None = None) -> str:
    """Fija ("es" o "en") o consulta el idioma de las figuras."""
    if nuevo is not None:
        if nuevo not in ("es", "en"):
            raise ValueError("idioma debe ser 'es' o 'en'")
        _IDIOMA["actual"] = nuevo
    return _IDIOMA["actual"]


def t(es: str, en: str) -> str:
    """Texto en el idioma activo."""
    return en if _IDIOMA["actual"] == "en" else es


def _fuente() -> list[str]:
    from matplotlib import font_manager

    disponibles = {f.name for f in font_manager.fontManager.ttflist}
    return ["Hanken Grotesk", "DejaVu Sans"] if "Hanken Grotesk" in disponibles else ["DejaVu Sans"]


def estilo(idioma_figuras: str | None = None) -> None:
    if idioma_figuras:
        idioma(idioma_figuras)
    mpl.rcParams.update({
        "figure.figsize": (8, 4.2), "figure.dpi": 120, "savefig.dpi": 200,
        "savefig.bbox": "tight", "font.family": _fuente(),
        "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": TINTA, "axes.labelcolor": TINTA, "xtick.color": TINTA,
        "ytick.color": TINTA, "axes.grid": True, "grid.color": CONCRETO, "grid.linewidth": 0.6,
        "axes.grid.axis": "y", "axes.prop_cycle": mpl.cycler(color=SERIES),
        "lines.linewidth": 2.0, "legend.frameon": False,
    })


def titulo(ax, texto: str, sintetico: bool = False, fuente: str = "", nota: bool = True, y_nota: float = -0.22) -> None:
    ax.set_title(texto + (t("  [SINTÉTICO]", "  [SYNTHETIC]") if sintetico else ""))
    if nota and (fuente or sintetico):
        nota = t("Datos sintéticos de práctica; no usar para conclusiones.",
                 "Synthetic practice data; not for conclusions.") if sintetico else ""
        etiqueta = t("Fuente", "Source")
        ax.annotate(" ".join(x for x in (f"{etiqueta}: {fuente}." if fuente else "", nota) if x),
                    xy=(0, y_nota), xycoords="axes fraction", fontsize=9, color=GRIS, ha="left")


def acento(ax, x0, x1) -> None:
    """Sombrea un intervalo con el amarillo de obra (un solo acento por figura)."""
    ax.axvspan(x0, x1, color=AMARILLO, alpha=0.35, lw=0)
