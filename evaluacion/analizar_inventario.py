"""Analiza el inventario conceptual antes y después del curso.

    python evaluacion/analizar_inventario.py --inventario RUTA.yaml --antes antes.csv --despues despues.csv [--salida informe.md]

Cada CSV tiene una fila por estudiante: una columna `estudiante` (cualquier identificador, idealmente
anónimo) y una columna por reactivo (INV-01, INV-02, …) con la letra elegida, A–D, en el orden en que
las opciones aparecen en el paquete QTI (construir.orden_entrega). En Canvas, deja desactivado el
orden aleatorio de las respuestas para que las letras coincidan. Una celda vacía cuenta como no respondida.

Reporta:
- puntaje promedio antes y después, y la ganancia normalizada de Hake del grupo,
  g = (después − antes) / (100 − antes), con puntajes en porcentaje y solo estudiantes con ambas pruebas;
- la ganancia por objetivo de aprendizaje;
- la frecuencia de cada error conceptual antes y después, según los distractores elegidos.
Hake (1998) sugiere leer g < 0.3 como baja, 0.3–0.7 como media y > 0.7 como alta.
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).parent))
from construir import orden_entrega  # noqa: E402

LETRAS = "ABCD"


def clave(inventario: list[dict]) -> dict[str, dict]:
    """Para cada reactivo: letra correcta, objetivo y código de error de cada letra incorrecta."""
    out = {}
    for it in inventario:
        ops = orden_entrega(it)["opciones"]   # las letras de Canvas, no las del YAML
        out[it["id"]] = {
            "correcta": LETRAS[[bool(o.get("correcta")) for o in ops].index(True)],
            "objetivo": it["objetivo"],
            "errores": {LETRAS[j]: o.get("error") for j, o in enumerate(ops) if not o.get("correcta")},
        }
    return out


def calificar(resp: pd.DataFrame, k: dict) -> pd.DataFrame:
    """Matriz estudiante × reactivo con 1 (correcta), 0 (incorrecta o vacía)."""
    resp = resp.set_index("estudiante")
    cols = [c for c in resp.columns if c in k]
    faltan = sorted(set(k) - set(cols))
    if faltan:
        raise ValueError(f"faltan columnas de reactivos en el CSV: {', '.join(faltan)}")
    return pd.DataFrame({c: (resp[c].astype(str).str.strip().str.upper() == k[c]["correcta"]).astype(int) for c in cols})


def errores(resp: pd.DataFrame, k: dict) -> Counter:
    c = Counter()
    for it, info in k.items():
        for letra in resp[it].dropna().astype(str).str.strip().str.upper():
            e = info["errores"].get(letra)
            if e:
                c[e] += 1
    return c


def hake(antes: float, despues: float) -> float:
    return float("nan") if antes >= 100 else (despues - antes) / (100 - antes)


def analizar(inventario: list[dict], antes: pd.DataFrame, despues: pd.DataFrame) -> dict:
    k = clave(inventario)
    pa, pd_ = calificar(antes, k), calificar(despues, k)
    ambos = pa.index.intersection(pd_.index)
    if len(ambos) == 0:
        raise ValueError("ningún estudiante aparece en ambas pruebas")
    pa, pd_ = pa.loc[ambos], pd_.loc[ambos]
    s_a, s_d = 100 * pa.mean(axis=1), 100 * pd_.mean(axis=1)
    por_obj = {}
    objetivos = defaultdict(list)
    for it, info in k.items():
        objetivos[info["objetivo"]].append(it)
    for o, its in sorted(objetivos.items()):
        a, d = 100 * pa[its].values.mean(), 100 * pd_[its].values.mean()
        por_obj[o] = {"reactivos": len(its), "antes": a, "despues": d, "g": hake(a, d)}
    n = len(ambos)
    ea = errores(antes.set_index("estudiante").loc[ambos], k)
    ed = errores(despues.set_index("estudiante").loc[ambos], k)
    return {
        "n": n, "antes": s_a.mean(), "despues": s_d.mean(), "g": hake(s_a.mean(), s_d.mean()),
        "g_individual_mediana": pd.Series([hake(a, d) for a, d in zip(s_a, s_d)]).median(),
        "por_objetivo": por_obj,
        "errores": {e: {"antes": ea.get(e, 0) / n, "despues": ed.get(e, 0) / n} for e in sorted(set(ea) | set(ed))},
    }


def informe(r: dict, nombres_error: dict | None = None) -> str:
    nombres_error = nombres_error or {}
    L = [
        "# Inventario conceptual · resultados", "",
        f"Estudiantes con ambas pruebas: **{r['n']}**", "",
        "| Medida | Valor |", "|---|---|",
        f"| Puntaje promedio antes | {r['antes']:.1f}% |",
        f"| Puntaje promedio después | {r['despues']:.1f}% |",
        f"| Ganancia normalizada del grupo (Hake) | {r['g']:.2f} |",
        f"| Mediana de la ganancia individual | {r['g_individual_mediana']:.2f} |", "",
        "## Por objetivo", "", "| Objetivo | Reactivos | Antes | Después | g |", "|---|---|---|---|---|",
    ]
    for o, v in r["por_objetivo"].items():
        L.append(f"| {o} | {v['reactivos']} | {v['antes']:.0f}% | {v['despues']:.0f}% | {v['g']:.2f} |")
    L += ["", "## Errores conceptuales (veces por estudiante)", "", "| Error | Antes | Después |", "|---|---|---|"]
    for e, v in sorted(r["errores"].items(), key=lambda x: -x[1]["antes"]):
        L.append(f"| {nombres_error.get(e, e)} | {v['antes']:.2f} | {v['despues']:.2f} |")
    L += ["", "Lectura de g según Hake (1998): menor a 0.3 baja, de 0.3 a 0.7 media, mayor a 0.7 alta."]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inventario", type=Path, required=True)
    ap.add_argument("--antes", type=Path, required=True)
    ap.add_argument("--despues", type=Path, required=True)
    ap.add_argument("--salida", type=Path)
    a = ap.parse_args(argv)
    inv = yaml.safe_load(a.inventario.read_text(encoding="utf-8"))
    r = analizar(inv, pd.read_csv(a.antes, dtype=str), pd.read_csv(a.despues, dtype=str))
    errs = yaml.safe_load((Path(__file__).parent / "errores.yaml").read_text(encoding="utf-8"))
    txt = informe(r, {k: v["es"] for k, v in errs.items()})
    if a.salida:
        a.salida.write_text(txt, encoding="utf-8")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
