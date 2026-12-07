"""Regenera todas las figuras del curso sin conexión.

    python figuras_curso.py                    # figuras en figuras/
    python figuras_curso.py --verificar-datos  # primero verifica sha256 de las instantáneas

Si una serie no tiene instantánea real, la figura usa datos sintéticos y lo dice en su título.
Termina con código 1 si alguna instantánea real no coincide con su hash.
"""
from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from vivienda import cargar, hamilton, hp  # noqa: E402
from vivienda import datos as D  # noqa: E402
from vivienda.costo_uso import Supuestos, costo_uso, precio_fundamental  # noqa: E402
from vivienda.graficas import estilo, titulo, AMARILLO, TINTA, GRIS  # noqa: E402

SALIDA = Path(__file__).resolve().parent / "figuras"

# Consolas de Windows: evitar errores al imprimir caracteres no ASCII
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass


def fig_cuatro_cuadrantes(ruta):
    """Diagrama de DiPasquale y Wheaton: espacio (renta), activos (precio), construcción, stock."""
    fig, ax = plt.subplots(figsize=(6.4, 6.4))
    ax.axhline(0, color=TINTA, lw=1.2), ax.axvline(0, color=TINTA, lw=1.2)
    ax.set_xlim(-1, 1), ax.set_ylim(-1, 1), ax.set_xticks([]), ax.set_yticks([]), ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    S0, R0, P0, C0 = 0.55, 0.5, 0.6, 0.35
    ax.plot([0.15, 0.9], [0.85, 0.15], color=TINTA)                       # I demanda de espacio
    ax.plot([0, -0.95], [0, 0.95 * R0 / P0], color=TINTA)                 # II P = R/uc
    ax.plot([-0.25, -0.95], [0, -0.75], color=TINTA)                      # III construcción
    ax.plot([0, 0.9], [0, -0.9 * C0 / S0], color=TINTA)                   # IV ajuste del stock
    sx, sy = 0.55, 0.5
    px = -sy * P0 / R0
    cy = -0.75 * (abs(px) - 0.25) / 0.7
    pts = [(sx, sy), (px, sy), (px, cy), (sx, cy)]
    ax.add_patch(plt.Polygon(pts, closed=True, fill=False, ls="--", color=GRIS, lw=1.2))
    ax.plot(*zip(*pts), "o", color=AMARILLO, mec=TINTA, ms=9, zorder=5)
    kw = dict(fontsize=11, color=TINTA)
    ax.text(0.97, -0.05, "Stock S", ha="right", va="top", **kw)
    ax.text(0.03, 0.97, "Renta R", va="top", **kw)
    ax.text(-0.97, -0.05, "Precio P", ha="left", va="top", **kw)
    ax.text(0.03, -0.97, "Construcción C", va="bottom", **kw)
    ax.text(0.62, 0.72, "I. Mercado de espacio\nR = D(S, Y)", fontsize=10)
    ax.text(-0.95, 0.12, "II. Mercado de activos\nP = R / uc", fontsize=10)
    ax.text(-0.55, -0.92, "III. Construcción\nC = f(P − costo)", fontsize=10)
    ax.text(0.45, -0.75, "IV. Stock\nΔS = C − δS", fontsize=10)
    ax.set_title("Modelo de cuatro cuadrantes (DiPasquale y Wheaton, 1992)")
    fig.savefig(ruta)
    plt.close(fig)


def fig_indices(ruta):
    """Tres índices de vivienda en logaritmos, base 2010 = 0, y sus ciclos de Hamilton."""
    series, sint = {}, False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for fid, et in [("shf_ipv_nacional", "SHF (México, avalúos)"),
                        ("dane_ipvn", "DANE IPVN (Colombia, vivienda nueva)"),
                        ("bcb_ivgr", "BCB IVG-R (Brasil, garantías)")]:
            s, f = cargar(fid)
            sint |= f.sintetico
            q = s.resample("QS").mean()
            series[et] = np.log(q) - np.log(q.loc["2010"].mean())
    fig, (a, b) = plt.subplots(2, 1, figsize=(8, 7), sharex=True, layout="constrained")
    for et, s in series.items():
        a.plot(s.index, s, label=et)
        b.plot(s.index, 100 * hamilton(s)["ciclo"], label=et)
    titulo(a, "Precios de vivienda nominales, log (2010 = 0)", sint, nota=False)
    a.legend(loc="upper left", fontsize=9)
    b.axhline(0, color=TINTA, lw=0.8)
    titulo(b, "Ciclo de Hamilton (h = 8, p = 4), % de la tendencia", sint,
           "SHF, DANE, BCB; elaboración propia")
    fig.savefig(ruta)
    plt.close(fig)


def fig_hamilton_vs_hp(ruta):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s, f = cargar("shf_ipv_nacional")
        p, _ = cargar("banxico_inpc")
    real = np.log(s / p.resample("QS").mean().reindex(s.index) * 100)
    fig, ax = plt.subplots()
    ax.plot(real.index, 100 * hamilton(real)["ciclo"], label="Hamilton (h=8, p=4)")
    ax.plot(real.index, 100 * hp(real)["ciclo"], label="HP (λ = 1600)", ls="--")
    ax.axhline(0, color=TINTA, lw=0.8)
    ax.legend()
    titulo(ax, "Ciclo del precio real de vivienda en México: Hamilton vs. HP", f.sintetico,
           "SHF e INEGI (INPC); elaboración propia")
    fig.savefig(ruta)
    plt.close(fig)


def fig_costo_uso(ruta):
    s = Supuestos()
    g = np.linspace(0.0, 0.15, 300)
    uc = costo_uso(s.i, s.tau, s.delta, s.gamma, g)
    pf = precio_fundamental(10_000, uc) / 1e6
    fig, ax = plt.subplots()
    ax.plot(100 * g, pf, color=TINTA)
    ax.axvline(100 * s.g, color=AMARILLO, lw=6, alpha=0.6)
    ax.set_xlabel("Apreciación nominal esperada g (% anual)")
    ax.set_ylabel("Precio fundamental (millones de pesos)")
    ax.set_ylim(0, 12)
    ax.annotate("escenario base g = 7%", xy=(7, float(precio_fundamental(10_000, costo_uso(
        s.i, s.tau, s.delta, s.gamma, s.g)) / 1e6)), xytext=(1, 6), fontsize=10,
        arrowprops=dict(arrowstyle="-", color=GRIS))
    titulo(ax, "Precio fundamental con renta de $10,000/mes, según g", False,
           "supuestos ilustrativos del Laboratorio 0 (i=11.6%, τ=0.1%, δ=2.5%, γ=2%)", y_nota=-0.24)
    fig.savefig(ruta)
    plt.close(fig)


FIGURAS = {"A1_cuatro_cuadrantes.png": fig_cuatro_cuadrantes,
           "A1_indices_y_ciclos.png": fig_indices,
           "A1_hamilton_vs_hp.png": fig_hamilton_vs_hp,
           "L0_precio_vs_g.png": fig_costo_uso}

from figuras_modelos import FIGURAS_MODELOS  # noqa: E402  (unidades A2–B5)

FIGURAS.update(FIGURAS_MODELOS)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verificar-datos", action="store_true")
    a = ap.parse_args(argv)
    codigo = 0
    if a.verificar_datos:
        v = D.verificar()
        if v.empty:
            print("Sin instantáneas reales: todas las figuras usarán datos sintéticos.")
        else:
            print(v.to_string(index=False))
            codigo = 0 if v["ok"].all() else 1
        print(D.estado()[["fuente", "datos", "verificado"]].to_string(index=False))
    estilo()
    SALIDA.mkdir(exist_ok=True)
    for nombre, fn in FIGURAS.items():
        fn(SALIDA / nombre)
        print("✓", nombre)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
