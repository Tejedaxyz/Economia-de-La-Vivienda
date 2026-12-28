"""Inserta el módulo de métricas anónimas (medios/analitica.js) en todas las páginas HTML del sitio armado.

Se ejecuta en el flujo de Pages sobre _site/, después de copiar páginas, diapositivas, anexo y tareas.
Así las páginas fuente del repositorio quedan intactas y una sola línea de configuración
(CODIGO en sitio/medios/analitica.js) activa o desactiva las métricas de todo el curso.

    python sitio/inyectar_analitica.py _site
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

MARCA = "medios/analitica.js"
YA = re.compile(r"<script[^>]*\bsrc=\"[^\"]*medios/analitica\.js\"", re.I)


def etiqueta(pagina: Path, raiz: Path) -> str:
    """<script> con la ruta relativa desde la página hasta _site/medios/analitica.js."""
    rel = os.path.relpath(raiz / MARCA, pagina.parent).replace(os.sep, "/")
    return f'<script src="{rel}" defer></script>'


def inyectar(html: str, tag: str) -> str | None:
    """Devuelve el HTML con la etiqueta antes de </head>; None si ya la tiene o no hay </head>."""
    if YA.search(html):
        return None
    i = html.lower().find("</head>")
    if i < 0:
        return None
    return html[:i] + tag + "\n" + html[i:]


def main(argv: list[str] | None = None) -> int:
    raiz = Path((argv or sys.argv[1:] or ["_site"])[0]).resolve()
    if not (raiz / MARCA).exists():
        print(f"Falta {raiz / MARCA}: copia sitio/medios antes de inyectar.", file=sys.stderr)
        return 1
    n = 0
    for p in sorted(raiz.rglob("*.html")):
        if "mathjax" in p.parts:
            continue
        nuevo = inyectar(p.read_text(encoding="utf-8"), etiqueta(p, raiz))
        if nuevo is not None:
            p.write_text(nuevo, encoding="utf-8")
            n += 1
    print(f"Métricas anónimas insertadas en {n} páginas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
