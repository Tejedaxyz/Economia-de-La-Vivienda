"""Línea de comandos: python -m vivienda {congelar,verificar,estado,sinteticos}."""
from __future__ import annotations

import argparse
import sys

from . import datos, sinteticos

# Consolas de Windows: evitar errores al imprimir caracteres no ASCII
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vivienda")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("congelar", help="descarga y congela fuentes con sha256")
    c.add_argument("--fuente", default="todas")
    c.add_argument("--inicio", default="2000-01-01")
    c.add_argument("--forzar", action="store_true", help="congelar aunque verificado: false")
    sub.add_parser("verificar", help="recalcula sha256 contra el manifiesto (sin conexión)")
    sub.add_parser("estado", help="qué series son reales y cuáles sintéticas")
    sub.add_parser("sinteticos", help="regenera datos/prueba/")
    a = ap.parse_args(argv)

    if a.cmd == "congelar":
        ids = list(datos.fuentes()) if a.fuente == "todas" else [a.fuente]
        fallas = 0
        for fid in ids:
            try:
                e = datos.congelar(fid, forzar=a.forzar, inicio=a.inicio)
                print(f"✓ {fid}: {e['filas']} obs, {e['primera']}–{e['ultima']}, sha256 {e['sha256'][:12]}…")
            except Exception as ex:  # informamos y seguimos con las demás
                fallas += 1
                print(f"✗ {fid}: {ex}", file=sys.stderr)
        return 1 if fallas == len(ids) else 0
    if a.cmd == "verificar":
        v = datos.verificar()
        if v.empty:
            print("Manifiesto vacío: aún no hay instantáneas reales (se usarán datos sintéticos).")
            return 0
        print(v.to_string(index=False))
        return 0 if v["ok"].all() else 1
    if a.cmd == "estado":
        print(datos.estado().to_string(index=False))
        return 0
    if a.cmd == "sinteticos":
        print("Escritas:", ", ".join(sinteticos.escribir(datos.rutas()["prueba"])))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
