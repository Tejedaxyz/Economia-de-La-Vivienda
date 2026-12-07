"""Costo de uso de la vivienda propia y precio fundamental.

Poterba (1984), Himmelberg, Mayer y Sinai (2005). En tasas anuales, en proporción (0.116 = 11.6%):

    uc = i + tau + delta + gamma - g

    i      costo de oportunidad o tasa hipotecaria nominal
    tau    predial efectivo (impuesto a la propiedad sobre valor)
    delta  depreciación más mantenimiento
    gamma  prima de riesgo y liquidez de ser propietario
    g      apreciación nominal esperada

En equilibrio de arbitraje entre rentar y comprar, la renta anual iguala el costo de uso:
R_anual = uc * P, de donde el precio fundamental es P* = R_anual / uc.

Las deducciones fiscales de intereses hipotecarios se incluyen con `t_ingreso` (tasa marginal
del ISR) y `deduce_intereses`: i_neto = i * (1 - t_ingreso). En México la deducción de intereses
reales tiene topes; el laboratorio discute cuándo vale la pena modelarla.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np


@dataclass(frozen=True)
class Supuestos:
    i: float = 0.116
    tau: float = 0.001
    delta: float = 0.025
    gamma: float = 0.02
    g: float = 0.07
    t_ingreso: float = 0.0
    deduce_intereses: bool = False

    def as_dict(self) -> dict:
        return asdict(self)


def costo_uso(i, tau, delta, gamma, g, t_ingreso=0.0, deduce_intereses=False):
    """Costo de uso anual (proporción del precio). Acepta escalares o arreglos (vectorizado)."""
    i = np.asarray(i, dtype=float)
    i_neto = i * (1 - t_ingreso) if deduce_intereses else i
    return i_neto + np.asarray(tau) + np.asarray(delta) + np.asarray(gamma) - np.asarray(g)


def precio_fundamental(renta_mensual, uc, piso=0.005):
    """P* = 12 R / uc. Devuelve NaN cuando uc <= piso: el precio no está acotado.

    Con apreciación esperada igual o mayor que el costo financiero más gastos, el arbitraje
    no fija un precio finito. Esa es la condición de una burbuja racional, no un error numérico.
    """
    uc = np.asarray(uc, dtype=float)
    r = 12.0 * np.asarray(renta_mensual, dtype=float)
    return np.where(uc > piso, r / np.where(uc > piso, uc, 1.0), np.nan)


def descomponer(s: Supuestos) -> dict[str, float]:
    """Contribución de cada componente al costo de uso, en puntos porcentuales."""
    i_eff = s.i * (1 - s.t_ingreso) if s.deduce_intereses else s.i
    return {
        "Tasa": 100 * i_eff,
        "Predial": 100 * s.tau,
        "Depreciación y mantenimiento": 100 * s.delta,
        "Prima de riesgo": 100 * s.gamma,
        "Apreciación esperada (−)": -100 * s.g,
    }


def brecha(precio_observado, renta_mensual, s: Supuestos) -> float:
    """Brecha porcentual entre precio observado y fundamental (positivo: sobre el fundamental)."""
    uc = costo_uso(s.i, s.tau, s.delta, s.gamma, s.g, s.t_ingreso, s.deduce_intereses)
    pf = precio_fundamental(renta_mensual, uc)
    return float(100 * (precio_observado / pf - 1))


def g_implicita(precio_observado, renta_mensual, s: Supuestos) -> float:
    """Apreciación esperada que hace que el precio observado sea el fundamental.

    Es la «predicción» que el mercado está haciendo implícitamente: útil para la discusión
    predicción vs. juicio (Gans, 2025).
    """
    uc_obs = 12.0 * renta_mensual / precio_observado
    i_eff = s.i * (1 - s.t_ingreso) if s.deduce_intereses else s.i
    return float(i_eff + s.tau + s.delta + s.gamma - uc_obs)
