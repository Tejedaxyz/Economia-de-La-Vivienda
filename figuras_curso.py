"""Regenera todas las figuras del curso sin conexión.

    python figuras_curso.py                    # figuras en figuras/ (es) y figuras/en/ (en)
    python figuras_curso.py --idioma en        # solo inglés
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
from vivienda.graficas import estilo, titulo, idioma, t, AMARILLO, TINTA, GRIS  # noqa: E402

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
    ax.text(0.03, 0.97, t("Renta R", "Rent R"), va="top", **kw)
    ax.text(-0.97, -0.05, t("Precio P", "Price P"), ha="left", va="top", **kw)
    ax.text(0.03, -0.97, t("Construcción C", "Construction C"), va="bottom", **kw)
    ax.text(0.62, 0.72, t("I. Mercado de espacio\nR = D(S, Y)", "I. Space market\nR = D(S, Y)"), fontsize=10)
    ax.text(-0.95, 0.12, t("II. Mercado de activos\nP = R / uc", "II. Asset market\nP = R / uc"), fontsize=10)
    ax.text(-0.55, -0.92, t("III. Construcción\nC = f(P − costo)", "III. Construction\nC = f(P − cost)"), fontsize=10)
    ax.text(0.45, -0.75, "IV. Stock\nΔS = C − δS", fontsize=10)
    ax.set_title(t("Modelo de cuatro cuadrantes (DiPasquale y Wheaton, 1992)", "Four-quadrant model (DiPasquale and Wheaton, 1992)"))
    fig.savefig(ruta)
    plt.close(fig)


def fig_indices(ruta):
    """Tres índices de vivienda en logaritmos, base 2010 = 0, y sus ciclos de Hamilton."""
    series, sint = {}, False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for fid, et in [("shf_ipv_nacional", t("SHF (México, avalúos)", "SHF (Mexico, appraisals)")),
                        ("dane_ipvn", t("DANE IPVN (Colombia, vivienda nueva)", "DANE IPVN (Colombia, new housing)")),
                        ("bcb_ivgr", t("BCB IVG-R (Brasil, garantías)", "BCB IVG-R (Brazil, collateral values)"))]:
            s, f = cargar(fid)
            sint |= f.sintetico
            q = s.resample("QS").mean()
            series[et] = np.log(q) - np.log(q.loc["2010"].mean())
    fig, (a, b) = plt.subplots(2, 1, figsize=(8, 7), sharex=True, layout="constrained")
    for et, s in series.items():
        a.plot(s.index, s, label=et)
        b.plot(s.index, 100 * hamilton(s)["ciclo"], label=et)
    titulo(a, t("Precios de vivienda nominales, log (2010 = 0)", "Nominal house prices, log (2010 = 0)"), sint, nota=False)
    a.legend(loc="upper left", fontsize=9)
    b.axhline(0, color=TINTA, lw=0.8)
    titulo(b, t("Ciclo de Hamilton (h = 8, p = 4), % de la tendencia", "Hamilton cycle (h = 8, p = 4), % of trend"), sint,
           t("SHF, DANE, BCB; elaboración propia", "SHF, DANE, BCB; own calculations"))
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
    titulo(ax, t("Ciclo del precio real de vivienda en México: Hamilton vs. HP", "Real house price cycle in Mexico: Hamilton vs. HP"), f.sintetico,
           t("SHF e INEGI (INPC); elaboración propia", "SHF and INEGI (CPI); own calculations"))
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
    ax.set_xlabel(t("Apreciación nominal esperada g (% anual)", "Expected nominal appreciation g (% per year)"))
    ax.set_ylabel(t("Precio fundamental (millones de pesos)", "Fundamental price (million pesos)"))
    ax.set_ylim(0, 12)
    ax.annotate(t("escenario base g = 7%", "baseline g = 7%"), xy=(7, float(precio_fundamental(10_000, costo_uso(
        s.i, s.tau, s.delta, s.gamma, s.g)) / 1e6)), xytext=(1, 6), fontsize=10,
        arrowprops=dict(arrowstyle="-", color=GRIS))
    titulo(ax, t("Precio fundamental con renta de $10,000/mes, según g", "Fundamental price with rent of $10,000/month, by g"), False,
           t("supuestos ilustrativos del Laboratorio 0 (i=11.6%, τ=0.1%, δ=2.5%, γ=2%)", "illustrative Lab 0 assumptions (i=11.6%, τ=0.1%, δ=2.5%, γ=2%)"), y_nota=-0.24)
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
    ap.add_argument("--idioma", choices=["es", "en", "ambos"], default="ambos",
                    help="es: figuras/; en: figuras/en/; ambos (por omisión)")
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
    for lang in (["es", "en"] if a.idioma == "ambos" else [a.idioma]):
        estilo(lang)
        salida = SALIDA if lang == "es" else SALIDA / "en"
        salida.mkdir(parents=True, exist_ok=True)
        for nombre, fn in FIGURAS.items():
            fn(salida / nombre)
            print("✓", lang, nombre)
    idioma("es")
    return codigo


if __name__ == "__main__":
    sys.exit(main())
