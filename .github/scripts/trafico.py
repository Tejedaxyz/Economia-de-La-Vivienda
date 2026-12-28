"""Guarda la serie larga del tráfico del repositorio (GitHub solo conserva 14 días).

Lee la API de tráfico con un token de lectura (secreto TRAFICO_TOKEN) y actualiza:

    datos/trafico/vistas.csv      fecha, vistas, visitantes_unicos
    datos/trafico/clones.csv      fecha, clones, clonadores_unicos
    datos/trafico/referentes.csv  corte, referente, visitas, unicos      (top de los últimos 14 días)
    datos/trafico/rutas.csv       corte, ruta, visitas, unicos           (top de los últimos 14 días)

El día en curso se omite porque está incompleto; los días ya guardados se actualizan con el valor
más reciente que da la API. Sin token, termina sin error y sin tocar nada.

    TRAFICO_TOKEN=... python .github/scripts/trafico.py
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

REPO = os.environ.get("GITHUB_REPOSITORY", "Tejedaxyz/Economia-de-La-Vivienda")
DESTINO = Path(__file__).resolve().parents[2] / "datos" / "trafico"


def api(ruta: str, token: str):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/traffic/{ruta}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def leer_serie(p: Path) -> dict[str, tuple[int, int]]:
    if not p.exists():
        return {}
    with p.open(encoding="utf-8") as f:
        return {r[0]: (int(r[1]), int(r[2])) for r in list(csv.reader(f))[1:] if r}


def fusionar(previa: dict[str, tuple[int, int]], dias: list[dict], hoy: str) -> dict[str, tuple[int, int]]:
    """Une la serie guardada con los días que devuelve la API; omite el día en curso."""
    out = dict(previa)
    for d in dias:
        fecha = d["timestamp"][:10]
        if fecha < hoy:
            out[fecha] = (int(d["count"]), int(d["uniques"]))
    return dict(sorted(out.items()))


def escribir_serie(p: Path, encabezado: list[str], serie: dict[str, tuple[int, int]]) -> None:
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(encabezado)
        w.writerows([k, *v] for k, v in serie.items())


def agregar_corte(p: Path, encabezado: list[str], corte: str, filas: list[list]) -> None:
    previas = []
    if p.exists():
        with p.open(encoding="utf-8") as f:
            previas = [r for r in list(csv.reader(f))[1:] if r and r[0] != corte]
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(encabezado)
        w.writerows(previas + [[corte, *r] for r in filas])


def main() -> int:
    token = os.environ.get("TRAFICO_TOKEN", "").strip()
    if not token:
        print("Sin TRAFICO_TOKEN: no se actualiza el tráfico (ver README, «Métricas y privacidad»).")
        return 0
    hoy = dt.datetime.now(dt.timezone.utc).date().isoformat()
    DESTINO.mkdir(parents=True, exist_ok=True)
    for ruta, clave, archivo, enc in (("views", "views", "vistas.csv", ["fecha", "vistas", "visitantes_unicos"]),
                                      ("clones", "clones", "clones.csv", ["fecha", "clones", "clonadores_unicos"])):
        datos = api(f"{ruta}?per=day", token)
        p = DESTINO / archivo
        escribir_serie(p, enc, fusionar(leer_serie(p), datos.get(clave, []), hoy))
    agregar_corte(DESTINO / "referentes.csv", ["corte", "referente", "visitas", "unicos"], hoy,
                  [[r["referrer"], r["count"], r["uniques"]] for r in api("popular/referrers", token)])
    agregar_corte(DESTINO / "rutas.csv", ["corte", "ruta", "visitas", "unicos"], hoy,
                  [[r["path"], r["count"], r["uniques"]] for r in api("popular/paths", token)])
    print(f"Tráfico actualizado en {DESTINO}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
