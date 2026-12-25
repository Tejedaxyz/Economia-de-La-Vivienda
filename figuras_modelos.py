"""Figuras de las unidades A2–B6: diagramas de los modelos del anexo y resultados de los mundos
simulados de los laboratorios. Se registran en `figuras_curso.FIGURAS`.

Las figuras teóricas no usan datos. Las de simulación dicen [SINTÉTICO] en el título.
"""
from __future__ import annotations

import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import norm

from vivienda import busqueda as Q, simulaciones as S, econometria as M
from vivienda.costo_uso import costo_uso
from vivienda.graficas import titulo, t, TINTA, GRIS, AMARILLO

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
    ax.set_xlabel(t("tasa hipotecaria i (%)", "mortgage rate i (%)")); ax.set_ylabel(t("razón precio/renta anual = 1/uc", "annual price-to-rent ratio = 1/uc")); ax.legend()
    titulo(ax, t("La razón precio/renta de equilibrio depende de tasas y expectativas", "The equilibrium price-to-rent ratio depends on rates and expectations"), False,
           t("costo de uso con τ=0.1%, δ=2.5%, γ=2% (anexo, sección 2)", "user cost with τ=0.1%, δ=2.5%, γ=2% (appendix, section 2)"), y_nota=-0.24)
    fig.savefig(ruta); plt.close(fig)


def a3_alonso_muth(ruta):
    x = np.linspace(0, 20, 200)
    fig, ax = plt.subplots()
    for tc, ls, et in [(0.03, "-", t("costo de transporte alto", "high commuting cost")), (0.015, "--", t("costo de transporte bajo", "low commuting cost"))]:
        p = (1 - tc * x) ** (1 / 0.3)
        ax.plot(x, np.where(p > 0, p, np.nan), ls=ls, color=TINTA, label=et)
    ax.set_xlabel(t("distancia al centro x (km)", "distance to the center x (km)")); ax.set_ylabel(t("renta por unidad de vivienda p(x)", "rent per unit of housing p(x)")); ax.legend()
    titulo(ax, t("Alonso–Muth: p′(x) = −t/q(x); el gradiente es convexo", "Alonso–Muth: p′(x) = −t/q(x); the gradient is convex"), False,
           t("U = c^0.7 q^0.3, ingreso normalizado a 1 (anexo, sección 5)", "U = c^0.7 q^0.3, income normalized to 1 (appendix, section 5)"), y_nota=-0.24)
    fig.savefig(ruta); plt.close(fig)


def a3_rosen_roback(ruta):
    w = np.linspace(0.6, 1.4, 100)
    fig, ax = plt.subplots(figsize=(6.4, 5))
    ax.plot(w, 1 + 1.6 * (w - 1), color=TINTA, label=t("hogares: V(w, r; s) = v̄", "households: V(w, r; s) = v̄"))
    ax.plot(w, 1 + 1.6 * (w - 1) + 0.25, "--", color=TINTA, label=t("hogares, con más amenidad", "households, higher amenity"))
    ax.plot(w, 1 - 1.2 * (w - 1), color=GRIS, label=t("empresas: C(w, r) = 1", "firms: C(w, r) = 1"))
    for (x0, y0) in [(1.0, 1.0), (1 - 0.25 / 2.8, 1 + 1.2 * 0.25 / 2.8)]:
        ax.plot(x0, y0, "o", color=AMARILLO, mec=TINTA, ms=10)
    ax.set_xlabel(t("salario w", "wage w")); ax.set_ylabel(t("renta r", "rent r")); _limpio(ax); ax.legend(fontsize=9)
    titulo(ax, t("Rosen–Roback: la amenidad sube rentas y baja salarios", "Rosen–Roback: the amenity raises rents and lowers wages"), False)
    fig.savefig(ruta); plt.close(fig)


def a4_elasticidad(ruta):
    q = np.linspace(0, 10, 100)
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.4), sharey=True, layout="constrained")
    for ax, (pend, et) in zip(axs, [(0.15, t("oferta elástica", "elastic supply")), (1.6, t("oferta inelástica", "inelastic supply"))]):
        ax.plot(q, 8 - 0.6 * q, color=TINTA, label=t("demanda", "demand"))
        ax.plot(q, 10.5 - 0.6 * q, "--", color=TINTA, label=t("demanda tras el choque", "demand after the shock"))
        ax.plot(q, 2 + pend * (q - 2), color=GRIS, lw=3, label=et)
        ax.set_ylim(0, 12); ax.set_xlabel(t("cantidad de vivienda", "housing quantity")); _limpio(ax)
        if pend < 1:
            ax.legend(fontsize=8, loc="upper right")
        ax.set_title(et, fontsize=12)
    axs[0].set_ylabel(t("precio", "price"))
    fig.suptitle(t("El mismo choque se va a cantidades o a precios según ε_S", "The same shock goes to quantities or to prices depending on ε_S"), x=0.02, ha="left",
                 fontweight="bold")
    fig.savefig(ruta); plt.close(fig)


def a5_envolvente(ruta):
    z = np.linspace(0.5, 10, 200)
    fig, ax = plt.subplots()
    ax.plot(z, 2 + 3 * np.sqrt(z), color=TINTA, lw=3, label=t("función hedónica p(z)", "hedonic function p(z)"))
    for z0 in [1.5, 4, 8]:
        p0, s0 = 2 + 3 * np.sqrt(z0), 3 / (2 * np.sqrt(z0))
        zz = np.linspace(z0 - 1.6, z0 + 1.6, 50)
        ax.plot(zz, p0 + s0 * (zz - z0) - 0.18 * (zz - z0) ** 2, "--", color=GRIS)
        ax.plot(z0, p0, "o", color=AMARILLO, mec=TINTA, ms=8)
    ax.set_xlabel(t("característica z (p. ej. m²)", "attribute z (e.g. m²)")); ax.set_ylabel(t("precio", "price")); _limpio(ax); ax.legend()
    titulo(ax, t("Rosen (1974): p(z) es la envolvente de las curvas de oferta de los compradores", "Rosen (1974): p(z) is the envelope of buyers' bid curves"), False)
    fig.savefig(ruta); plt.close(fig)


def a6_evento(ruta):
    lt = S.linea_transporte()
    att = M.did_escalonado(lt, "log_ipv", "colonia", "anio", "cohorte")
    fig, ax = plt.subplots()
    ax.axhline(0, color=TINTA, lw=0.8); ax.axvline(-0.5, color=GRIS, ls=":")
    ax.plot(att.index, 100 * att.att, "o-", color=TINTA)
    ax.set_xlabel(t("años desde la apertura de la estación", "years since the station opened")); ax.set_ylabel(t("efecto en precios (%)", "effect on prices (%)"))
    titulo(ax, t("Estudio de eventos con cohortes escalonadas", "Event study with staggered cohorts"), True, t("Laboratorio A6", "Lab A6"))
    fig.savefig(ruta); plt.close(fig)


def b1_capital_negativo(ruta):
    ltv = np.linspace(0.6, 0.97, 100)
    fig, ax = plt.subplots()
    for mu, sig, ls in [(0.04, 0.06, "-"), (0.0, 0.10, "--"), (-0.02, 0.12, ":")]:
        tasa, plazo, h = 0.10, 20, 3
        a = tasa / (1 - (1 + tasa) ** -plazo)
        B = ltv * ((1 + tasa) ** h - a / tasa * ((1 + tasa) ** h - 1))
        p = norm.cdf((np.log(B) - (mu - sig ** 2 / 2) * h) / (sig * np.sqrt(h)))
        ax.plot(100 * ltv, 100 * p, ls=ls, color=TINTA, label=f"μ = {mu}, σ = {sig}")
    ax.set_xlabel(t("LTV inicial (%)", "initial LTV (%)")); ax.set_ylabel(t("Pr(capital negativo a 3 años) (%)", "Pr(negative equity at 3 years) (%)")); ax.legend()
    titulo(ax, t("La opción de impago: LTV alto y volatilidad regional", "The default option: high LTV and regional volatility"), False,
           t("precios lognormales, tasa 10%, plazo 20 años (anexo, sección 12)", "lognormal prices, 10% rate, 20-year term (appendix, section 12)"), y_nota=-0.24)
    fig.savefig(ruta); plt.close(fig)


def b2_irf(ruta):
    mv = S.macro_vivienda()
    lp = M.proyecciones_locales(mv.log_precio_real, mv.sorpresa, H=36)
    v = np.array(mv.attrs["verdad"]["irf_precio"])[:37]
    fig, ax = plt.subplots()
    ax.fill_between(lp.index, 100 * lp.li90, 100 * lp.ls90, color=GRIS, alpha=0.3, lw=0, label=t("banda 90%", "90% band"))
    ax.plot(lp.index, 100 * lp.beta, color=TINTA, label=t("proyecciones locales", "local projections"))
    ax.plot(np.arange(37), 100 * v, "--", color=AMARILLO, lw=3, label=t("respuesta verdadera", "true response"))
    ax.axhline(0, color=TINTA, lw=0.8); ax.set_xlabel(t("meses", "months")); ax.set_ylabel(t("% ante +100 pb", "% after +100 bp")); ax.legend()
    titulo(ax, t("Precio real de vivienda ante una sorpresa monetaria", "Real house price after a monetary surprise"), True, t("Laboratorio B2", "Lab B2"))
    fig.savefig(ruta); plt.close(fig)


def b3_incidencia(ruta):
    es = np.linspace(0, 5, 200)
    fig, ax = plt.subplots()
    for ed, ls in [(0.5, "-"), (1.0, "--"), (2.0, ":")]:
        ax.plot(es, 100 * ed / (ed + es), ls=ls, color=TINTA, label=f"ε_D = {ed}")
    ax.set_xlabel(t("elasticidad de oferta ε_S", "supply elasticity ε_S")); ax.set_ylabel(t("% del subsidio que se va al precio", "% of the subsidy passed into price")); ax.legend()
    titulo(ax, t("Con oferta inelástica, el subsidio a la demanda se capitaliza", "With inelastic supply, a demand subsidy is capitalized"), False,
           t("incidencia: P̂ = ε_D σ / (ε_D + ε_S) (anexo, sección 14)", "incidence: P̂ = ε_D σ / (ε_D + ε_S) (appendix, section 14)"), y_nota=-0.24)
    fig.savefig(ruta); plt.close(fig)


def b3_frontera(ruta):
    s, _ = S.accesibilidad()
    fig, ax = plt.subplots()
    ax.scatter(s.suelo_m2, s.accesibilidad / 1000, color=TINTA, s=25)
    ax.set_xlabel(t("costo de suelo ($/m²)", "land cost ($/m²)")); ax.set_ylabel(t("accesibilidad al empleo (miles)", "job accessibility (thousands)"))
    titulo(ax, t("Lo barato está lejos del empleo", "Cheap land is far from jobs"), True, t("Laboratorio B3", "Lab B3"))
    fig.savefig(ruta); plt.close(fig)


def b4_rd(ruta):
    ti = S.titulacion()
    x = -(ti.anio_asentamiento - 2000)
    b = ti.groupby(pd.cut(x, np.arange(-10, 10.5, 0.5)), observed=True).horas_fuera.mean()
    fig, ax = plt.subplots()
    ax.scatter([i.mid for i in b.index], b.values, color=TINTA, s=18)
    ax.axvline(0, color=AMARILLO, lw=3)
    ax.set_xlabel(t("años de asentamiento antes del corte", "years settled before the cutoff")); ax.set_ylabel(t("horas semanales fuera de casa", "weekly hours worked outside the home"))
    titulo(ax, t("Titulación: salto en el corte de elegibilidad", "Titling: jump at the eligibility cutoff"), True, t("Laboratorio B4", "Lab B4"))
    fig.savefig(ruta); plt.close(fig)


def b5_renta_corta(ruta):
    rc = S.renta_corta()
    tray = rc.assign(q=pd.qcut(rc.turismo, 4, labels=False)).groupby(["anio", "q"]).pct_anuncios.mean().unstack()
    fig, ax = plt.subplots()
    for q, ls in zip(tray.columns, ["-", "--", "-.", ":"]):
        ax.plot(tray.index, tray[q], ls=ls, color=TINTA, label=t(f"cuartil {q + 1} de atractivo turístico", f"tourist-appeal quartile {q + 1}"))
    ax.set_ylabel(t("% de vivienda anunciada", "% of housing listed")); ax.legend(fontsize=9)
    titulo(ax, t("Exposición × choque global: la lógica del instrumento", "Exposure × global shock: the logic of the instrument"), True, t("Laboratorio B5", "Lab B5"))
    fig.savefig(ruta); plt.close(fig)


def b6_aceptacion(ruta):
    x = np.linspace(0, 1, 400)
    inq, prop = (Q.reserva(K)["omega"] + np.minimum(1.2 * x, 0.024 * K) for K in (5, 30))
    fig, ax = plt.subplots()
    ax.fill_between(x, inq, prop, where=prop < inq, color=AMARILLO, alpha=0.55, lw=0)
    ax.fill_between(x, inq, prop, where=prop > inq, color=GRIS, alpha=0.25, lw=0)
    ax.plot(x, prop, color=TINTA, label=t("propietaria (K = 30)", "owner (K = 30)"))
    ax.plot(x, inq, "--", color=TINTA, label=t("inquilina (K = 5)", "renter (K = 5)"))
    ax.annotate(t("la propietaria acepta,\nla inquilina no", "the owner accepts,\nthe renter does not"),
                xy=(0.12, 1.45), xytext=(0.02, 1.74), fontsize=10, arrowprops=dict(arrowstyle="-", color=TINTA, lw=0.8))
    ax.text(0.62, 1.68, t("la inquilina acepta,\nla propietaria no", "the renter accepts,\nthe owner does not"), fontsize=10)
    ax.set_xlim(0, 1), ax.set_ylim(1.1, 2.0)
    ax.set_xlabel(t("distancia del empleo a la vivienda actual, x", "distance of the job from the current home, x"))
    ax.set_ylabel(t("menor salario aceptable", "lowest acceptable wage")); ax.legend(loc="lower right")
    titulo(ax, t("Tener casa propia cambia qué empleos se aceptan", "Owning a home changes which jobs are accepted"), False,
           t("modelo del anexo, sección 16; parámetros ilustrativos", "model of the appendix, section 16; illustrative parameters"), y_nota=-0.24)
    fig.savefig(ruta); plt.close(fig)


def b6_tenencia(ruta):
    o = np.linspace(0, 0.95, 80)
    fig, ejes = plt.subplots(1, 2, figsize=(9.6, 4.2), sharey=True)
    for ax, xi, et in zip(ejes, (1.0, 1.75), (t("Misma intensidad de búsqueda (ξ = 1)", "Same search intensity (ξ = 1)"),
                                              t("Más búsqueda cerca de casa (ξ = 1.75)", "More search near home (ξ = 1.75)"))):
        d = 100 * pd.DataFrame([Q.tenencia_desempleo(v, xi=xi) for v in o])
        ax.plot(100 * o, d.inquilinos, "--", color=GRIS, label=t("inquilinos", "renters"))
        ax.plot(100 * o, d.propietarios, color=GRIS, label=t("propietarios", "owners"))
        ax.plot(100 * o, d.total, color=TINTA, lw=3, label="total")
        ax.set_xlabel(t("tasa de propiedad (%)", "ownership rate (%)")); ax.set_ylim(3, 6)
        titulo(ax, et, False)
    ejes[0].set_ylabel(t("tasa de desempleo (%)", "unemployment rate (%)")); ejes[1].legend(loc="upper right")
    ejes[0].annotate(t("Fuente: modelo del anexo, sección 16; parámetros ilustrativos.", "Source: model of the appendix, section 16; illustrative parameters."),
                     xy=(0, -0.24), xycoords="axes fraction", fontsize=9, color=GRIS)
    fig.tight_layout(); fig.savefig(ruta); plt.close(fig)


def b6_micro_macro(ruta):
    r = S.regiones_tenencia()
    o, u, z = r.propiedad, r.u_total, r.historia_titulacion
    mco = np.cov(o, u)[0, 1] / o.var()
    vi = np.cov(z, u)[0, 1] / np.cov(z, o)[0, 1]
    g = np.array([0.2, 0.8])
    fig, ax = plt.subplots()
    ax.scatter(100 * o, u, s=12, color=GRIS, alpha=0.6, lw=0)
    ax.plot(100 * g, u.mean() + mco * (g - o.mean()), "--", color=TINTA, label=t(f"MCO: {mco:.1f}", f"OLS: {mco:.1f}"))
    ax.plot(100 * g, u.mean() + vi * (g - o.mean()), color=TINTA, lw=3, label=t(f"instrumento: {vi:.1f}", f"instrument: {vi:.1f}"))
    ax.set_xlabel(t("tasa de propiedad de la región (%)", "ownership rate of the region (%)")); ax.set_ylabel(t("desempleo total (%)", "total unemployment (%)"))
    ax.legend(title=t("puntos de desempleo al pasar de 0 a 100% de propiedad", "points of unemployment from 0 to 100% ownership"), fontsize=10, title_fontsize=9, loc="upper left")
    titulo(ax, t("Entre regiones, MCO exagera el efecto", "Across regions, OLS overstates the effect"), True, t("Laboratorio B6", "Lab B6"))
    fig.savefig(ruta); plt.close(fig)


FIGURAS_MODELOS = {
    "A2_precio_renta.png": a2_precio_renta, "A3_alonso_muth.png": a3_alonso_muth,
    "A3_rosen_roback.png": a3_rosen_roback, "A4_elasticidad.png": a4_elasticidad,
    "A5_envolvente.png": a5_envolvente, "A6_evento.png": a6_evento,
    "B1_capital_negativo.png": b1_capital_negativo, "B2_irf.png": b2_irf,
    "B3_incidencia.png": b3_incidencia, "B3_frontera.png": b3_frontera,
    "B4_rd.png": b4_rd, "B5_renta_corta.png": b5_renta_corta,
    "B6_aceptacion.png": b6_aceptacion, "B6_tenencia.png": b6_tenencia, "B6_micro_macro.png": b6_micro_macro,
}
