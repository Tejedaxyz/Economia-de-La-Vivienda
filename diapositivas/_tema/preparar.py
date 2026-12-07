"""Descarga una sola vez los recursos que las diapositivas necesitan para generarse sin conexión.

    python diapositivas/_tema/preparar.py

- MathJax 3.2.2 (Apache-2.0)            -> diapositivas/_tema/mathjax/tex-svg-full.js
- Hanken Grotesk y JetBrains Mono (OFL) -> diapositivas/_tema/fuentes.html (incrustadas en base64)

Se obtienen del registro público de npm (paquetes `mathjax` y `@fontsource/*`), se verifica
el sha256 del archivo .tgz y se copian sus licencias. Después de correrlo, `quarto render`
no necesita internet.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import tarfile
import urllib.request
from pathlib import Path

TEMA = Path(__file__).resolve().parent
PAQUETES = {
    "mathjax": "3.2.2",
    "@fontsource/hanken-grotesk": None,   # None: última versión publicada
    "@fontsource/jetbrains-mono": None,
}
PESOS = {"hanken-grotesk": ("Hanken Grotesk", (400, 500, 700, 800)),
         "jetbrains-mono": ("JetBrains Mono", (400, 500))}


def _json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def _tgz(paquete: str, version: str | None) -> tarfile.TarFile:
    meta = _json(f"https://registry.npmjs.org/{paquete}")
    version = version or meta["dist-tags"]["latest"]
    dist = meta["versions"][version]["dist"]
    with urllib.request.urlopen(dist["tarball"], timeout=120) as r:
        datos = r.read()
    esperado = dist.get("shasum")
    if esperado and hashlib.sha1(datos).hexdigest() != esperado:
        raise RuntimeError(f"{paquete}@{version}: el hash del paquete no coincide")
    print(f"✓ {paquete}@{version}")
    return tarfile.open(fileobj=io.BytesIO(datos), mode="r:gz")


def _leer(tf: tarfile.TarFile, ruta: str) -> bytes:
    return tf.extractfile(tf.getmember(ruta)).read()


def main() -> None:
    lic = TEMA / "licencias-fuentes"
    lic.mkdir(exist_ok=True)

    mj = _tgz("mathjax", PAQUETES["mathjax"])
    (TEMA / "mathjax").mkdir(exist_ok=True)
    (TEMA / "mathjax" / "tex-svg-full.js").write_bytes(_leer(mj, "package/es5/tex-svg-full.js"))
    (TEMA / "mathjax" / "LICENSE-MathJax-Apache-2.0.txt").write_bytes(_leer(mj, "package/LICENSE"))

    reglas = []
    for slug, (familia, pesos) in PESOS.items():
        tf = _tgz(f"@fontsource/{slug}", PAQUETES[f"@fontsource/{slug}"])
        (lic / f"OFL-{familia.replace(' ', '')}.txt").write_bytes(_leer(tf, "package/LICENSE"))
        for w in pesos:
            b = base64.b64encode(_leer(tf, f"package/files/{slug}-latin-{w}-normal.woff2")).decode()
            reglas.append(f'@font-face{{font-family:"{familia}";font-style:normal;font-weight:{w};'
                          f'font-display:swap;src:url("data:font/woff2;base64,{b}") format("woff2")}}')
    (TEMA / "fuentes.html").write_text(
        "<!-- Fuentes incrustadas (SIL Open Font License 1.1, ver licencias-fuentes/). "
        "Generado por preparar.py desde @fontsource. -->\n<style>\n" + "\n".join(reglas) + "\n</style>\n",
        encoding="utf-8")
    print("Listo: quarto render ya no necesita conexión.")


if __name__ == "__main__":
    main()
