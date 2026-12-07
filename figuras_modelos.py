"""Figuras de las unidades A2–B5: diagramas de los modelos del anexo y resultados de los mundos
simulados de los laboratorios. Se registran en `figuras_curso.FIGURAS`.

Las figuras teóricas no usan datos. Las de simulación dicen [SINTÉTICO] en el título.
"""
from __future__ import annotations

import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import norm

from vivienda import simulaciones as S, econometria as M
from vivienda.costo_uso import costo_uso
from vivienda.graficas import titulo, TINTA, GRIS, AMARILLO

warnings.filterwarnings("ignore")


def _limpio(ax):
    ax.set_xticks([]), ax.set_yticks([]), ax.grid(False)


def a2_precio_renta(ruta):
    i = np.linspace(0.05, 0.16, 200)
    fig, ax = plt.subplots()
    for g, ls in [(0.03, ":"), (0.05, "--"), (0.07, "-")]:
        uc = costo_uso(i, 0.001, 0.025, 0.02, g)
        ax.plot(100 * i, np.where(uc > 0.01, 1 / uc, np.nan), ls=ls, color=TINTA, label=f"g = {100*g:.0f}%")
    ax.set_ylim(0, 40)
    ax.set_xlabel("tasa hipotecaria i (%)"); ax.set_ylabel("razón precio/renta anual = 1/uc"); ax.legend()
    titulo(ax, "La razón precio/renta de equilibrio depende de tasas y expectativas", False,
           "costo de uso con τ=0.1%, δ=2.5%, γ=2% (anexo, sección 2)", y_nota=-0.24)
    fig.savefig(ruta); plt.close(fig)


def a3_alonso_muth(ruta):
    x = np.linspace(0, 20, 200)
    fig, ax = plt.subplots()
    for t, ls, et in [(0.03, "-", "costo de transporte alto"), (0.015, "--", "costo de transporte bajo")]:
        p = (1 - t * x) ** (1 / 0.3)
        ax.plot(x, np.where(p > 0, p, np.nan), ls=ls, color=TINTA, label=et)
    ax.set_xlabel("distancia al centro x (km)"); ax.set_ylabel("renta por unidad de vivienda p(x)"); ax.legend()
    titulo(ax, "Alonso–Muth: p′(x) = −t/q(x); el gradiente es convexo", False,
           "U = c^0.7 q^0.3, ingreso normalizado a 1 (anexo, sección 5)", y_nota=-0.24)
    fig.savefig(ruta); plt.close(fig)


def a3_rosen_roback(ruta):
    w = np.linspace(0.6, 1.4, 100)
    fig, ax = plt.subplots(figsize=(6.4, 5))
    ax.plot(w, 1 + 1.6 * (w - 1), color=TINTA, label="hogares: V(w, r; s) = v̄")
    ax.plot(w, 1 + 1.6 * (w - 1) + 0.25, "--", color=TINTA, label="hogares, con más amenidad")
    ax.plot(w, 1 - 1.2 * (w - 1), color=GRIS, label="empresas: C(w, r) = 1")
    for (x0, y0) in [(1.0, 1.0), (1 - 0.25 / 2.8, 1 + 1.2 * 0.25 / 2.8)]:
        ax.plot(x0, y0, "o", color=AMARILLO, mec=TINTA, ms=10)
    ax.set_xlabel("salario w"); ax.set_ylabel("renta r"); _limpio(ax); ax.legend(fontsize=9)
    titulo(ax, "Rosen–Roback: la amenidad sube rentas y baja salarios", False)
    fig.savefig(ruta); plt.close(fig)


def a4_elasticidad(ruta):
    q = np.linspace(0, 10, 100)
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.4), sharey=True, layout="constrained")
    for ax, (pend, et) in zip(axs, [(0.15, "oferta elástica"), (1.6, "oferta inelástica")]):
        ax.plot(q, 8 - 0.6 * q, color=TINTA, label="demanda")
        ax.plot(q, 10.5 - 0.6 * q, "--", color=TINTA, label="demanda tras el choque")
        ax.plot(q, 2 + pend * (q - 2), color=GRIS, lw=3, label=et)
        ax.set_ylim(0, 12); ax.set_xlabel("cantidad de vivienda"); _limpio(ax)
        if pend < 1:
            ax.legend(fontsize=8, loc="upper right")
        ax.set_title(et, fontsize=12)
    axs[0].set_ylabel("precio")
    fig.suptitle("El mismo choque se va a cantidades o a precios según ε_S", x=0.02, ha="left",
                 fontweight="bold")
    fig.savefig(ruta); plt.close(fig)


def a5_envolvente(ruta):
    z = np.linspace(0.5, 10, 200)
    fig, ax = plt.subplots()
    ax.plot(z, 2 + 3 * np.sqrt(z), color=TINTA, lw=3, label="función hedónica p(z)")
    for z0 in [1.5, 4, 8]:
        p0, s0 = 2 + 3 * np.sqrt(z0), 3 / (2 * np.sqrt(z0))
        zz = np.linspace(z0 - 1.6, z0 + 1.6, 50)
        ax.plot(zz, p0 + s0 * (zz - z0) - 0.18 * (zz - z0) ** 2, "--", color=GRIS)
        ax.plot(z0, p0, "o", color=AMARILLO, mec=TINTA, ms=8)
    ax.set_xlabel("característica z (p. ej. m²)"); ax.set_ylabel("precio"); _limpio(ax); ax.legend()
    titulo(ax, "Rosen (1974): p(z) es la envolvente de las curvas de oferta de los compradores", False)
    fig.savefig(ruta); plt.close(fig)


def a6_evento(ruta):
    lt = S.linea_transporte()
    att = M.did_escalonado(lt, "log_ipv", "colonia", "anio", "cohorte")
    fig, ax = plt.subplots()
    ax.axhline(0, color=TINTA, lw=0.8); ax.axvline(-0.5, color=GRIS, ls=":")
    ax.plot(att.index, 100 * att.att, "o-", color=TINTA)
    ax.set_xlabel("años desde la apertura de la estación"); ax.set_ylabel("efecto en precios (%)")
    titulo(ax, "Estudio de eventos con cohortes escalonadas", True, "Laboratorio A6")
    fig.savefig(ruta); plt.close(fig)


def b1_capital_negativo(ruta):
    ltv = np.linspace(0.6, 0.97, 100)
    fig, ax = plt.subplots()
    for mu, sig, ls in [(0.04, 0.06, "-"), (0.0, 0.10, "--"), (-0.02, 0.12, ":")]:
        tasa, plazo, t = 0.10, 20, 3
        a = tasa / (1 - (1 + tasa) ** -plazo)
        B = ltv * ((1 + tasa) ** t - a / tasa * ((1 + tasa) ** t - 1))
        p = norm.cdf((np.log(B) - (mu - sig ** 2 / 2) * t) / (sig * np.sqrt(t)))
        ax.plot(100 * ltv, 100 * p, ls=ls, color=TINTA, label=f"μ = {mu}, σ = {sig}")
    ax.set_xlabel("LTV inicial (%)"); ax.set_ylabel("Pr(capital negativo a 3 años) (%)"); ax.legend()
    titulo(ax, "La opción de impago: LTV alto y volatilidad regional", False,
           "precios lognormales, tasa 10%, plazo 20 años (anexo, sección 12)", y_nota=-0.24)
    fig.savefig(ruta); plt.close(fig)


def b2_irf(ruta):
    mv = S.macro_vivienda()
    lp = M.proyecciones_locales(mv.log_precio_real, mv.sorpresa, H=36)
    v = np.array(mv.attrs["verdad"]["irf_precio"])[:37]
    fig, ax = plt.subplots()
    ax.fill_between(lp.index, 100 * lp.li90, 100 * lp.ls90, color=GRIS, alpha=0.3, lw=0, label="banda 90%")
    ax.plot(lp.index, 100 * lp.beta, color=TINTA, label="proyecciones locales")
    ax.plot(np.arange(37), 100 * v, "--", color=AMARILLO, lw=3, label="respuesta verdadera")
    ax.axhline(0, color=TINTA, lw=0.8); ax.set_xlabel("meses"); ax.set_ylabel("% ante +100 pb"); ax.legend()
    titulo(ax, "Precio real de vivienda ante una sorpresa monetaria", True, "Laboratorio B2")
    fig.savefig(ruta); plt.close(fig)


def b3_incidencia(ruta):
    es = np.linspace(0, 5, 200)
    fig, ax = plt.subplots()
    for ed, ls in [(0.5, "-"), (1.0, "--"), (2.0, ":")]:
        ax.plot(es, 100 * ed / (ed + es), ls=ls, color=TINTA, label=f"ε_D = {ed}")
    ax.set_xlabel("elasticidad de oferta ε_S"); ax.set_ylabel("% del subsidio que se va al precio"); ax.legend()
    titulo(ax, "Con oferta inelástica, el subsidio a la demanda se capitaliza", False,
           "incidencia: P̂ = ε_D σ / (ε_D + ε_S) (anexo, sección 14)", y_nota=-0.24)
    fig.savefig(ruta); plt.close(fig)


def b3_frontera(ruta):
    s, _ = S.accesibilidad()
    fig, ax = plt.subplots()
    ax.scatter(s.suelo_m2, s.accesibilidad / 1000, color=TINTA, s=25)
    ax.set_xlabel("costo de suelo ($/m²)"); ax.set_ylabel("accesibilidad al empleo (miles)")
    titulo(ax, "Lo barato está lejos del empleo", True, "Laboratorio B3")
    fig.savefig(ruta); plt.close(fig)


def b4_rd(ruta):
    t = S.titulacion()
    x = -(t.anio_asentamiento - 2000)
    b = t.groupby(pd.cut(x, np.arange(-10, 10.5, 0.5)), observed=True).horas_fuera.mean()
    fig, ax = plt.subplots()
    ax.scatter([i.mid for i in b.index], b.values, color=TINTA, s=18)
    ax.axvline(0, color=AMARILLO, lw=3)
    ax.set_xlabel("años de asentamiento antes del corte"); ax.set_ylabel("horas semanales fuera de casa")
    titulo(ax, "Titulación: salto en el corte de elegibilidad", True, "Laboratorio B4")
    fig.savefig(ruta); plt.close(fig)


def b5_renta_corta(ruta):
    rc = S.renta_corta()
    tray = rc.assign(q=pd.qcut(rc.turismo, 4, labels=False)).groupby(["anio", "q"]).pct_anuncios.mean().unstack()
    fig, ax = plt.subplots()
    for q, ls in zip(tray.columns, ["-", "--", "-.", ":"]):
        ax.plot(tray.index, tray[q], ls=ls, color=TINTA, label=f"cuartil {q + 1} de atractivo turístico")
    ax.set_ylabel("% de vivienda anunciada"); ax.legend(fontsize=9)
    titulo(ax, "Exposición × choque global: la lógica del instrumento", True, "Laboratorio B5")
    fig.savefig(ruta); plt.close(fig)


FIGURAS_MODELOS = {
    "A2_precio_renta.png": a2_precio_renta, "A3_alonso_muth.png": a3_alonso_muth,
    "A3_rosen_roback.png": a3_rosen_roback, "A4_elasticidad.png": a4_elasticidad,
    "A5_envolvente.png": a5_envolvente, "A6_evento.png": a6_evento,
    "B1_capital_negativo.png": b1_capital_negativo, "B2_irf.png": b2_irf,
    "B3_incidencia.png": b3_incidencia, "B3_frontera.png": b3_frontera,
    "B4_rd.png": b4_rd, "B5_renta_corta.png": b5_renta_corta,
}
