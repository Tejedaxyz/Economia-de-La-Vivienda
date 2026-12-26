"""Comprobaciones de autoevaluación para los laboratorios.

Cada laboratorio tiene celdas «Comprueba tu comprensión»: el estudiante calcula algo a mano, lo escribe
en una variable y llama a `comprobar(clave, respuesta, **contexto)`. La función dice si la respuesta es
correcta y, si no, da una pista ligada al error conceptual más probable. **Nunca imprime el valor
correcto.** Si la respuesta es `None`, solo recuerda qué falta; así los notebooks se ejecutan completos
en la integración continua.

Es una herramienta formativa: el código es abierto y quien lo lea puede deducir los valores. No se usa
para calificar.
"""
from __future__ import annotations

import math

import numpy as np

from .costo_uso import Supuestos, costo_uso
from .graficas import t

__all__ = ["comprobar", "CLAVES"]


def _uc(s: Supuestos) -> float:
    return float(costo_uso(s.i, s.tau, s.delta, s.gamma, s.g))


def _cerca(a: float, b: float, tol_abs: float = 0.0, tol_rel: float = 0.0) -> bool:
    return abs(a - b) <= max(tol_abs, tol_rel * abs(b))


def _como_decimal(x: float) -> float:
    """Acepta 0.092 o 9.2 para 9.2%."""
    return x / 100 if abs(x) > 1 else x


# Cada comprobación devuelve (correcta, pista). La pista nunca contiene el valor correcto.
def _l0_uc(r, s: Supuestos):
    r, v = _como_decimal(r), _uc(s)
    if _cerca(r, v, 0.0006):
        return True, ""
    if _cerca(r, v + s.g, 0.0006):
        return False, t("¿Restaste la plusvalía esperada g? Es una ganancia del dueño: reduce el costo de uso.",
                        "Did you subtract expected appreciation g? It is a gain to the owner: it lowers the user cost.")
    if _cerca(r, v + 2 * s.g, 0.0006):
        return False, t("La plusvalía se resta, no se suma: uc = i + τ + δ + γ − g.",
                        "Appreciation is subtracted, not added: uc = i + τ + δ + γ − g.")
    if _cerca(r, s.i - s.g, 0.0006):
        return False, t("Faltan el predial τ, la depreciación δ y la prima de riesgo γ.",
                        "Property tax τ, depreciation δ and the risk premium γ are missing.")
    return False, t("Revisa la suma término a término con los valores de la tabla de supuestos.",
                    "Check the sum term by term with the values in the assumptions table.")


def _l0_pf(r, s: Supuestos, renta: float):
    uc = _uc(s)
    v = 12 * renta / uc
    if _cerca(r, v, tol_rel=0.01):
        return True, ""
    if _cerca(r, renta / uc, tol_rel=0.01):
        return False, t("La renta es mensual y el costo de uso es anual: convierte la renta a anual.",
                        "Rent is monthly and the user cost is annual: convert rent to annual.")
    if _cerca(r, 12 * renta / (uc + s.g), tol_rel=0.01):
        return False, t("Ese precio corresponde a un costo de uso sin restar g. Revisa uc primero.",
                        "That price corresponds to a user cost without subtracting g. Check uc first.")
    if _cerca(r, 12 * renta * uc, tol_rel=0.01):
        return False, t("P* = R / uc: se divide entre el costo de uso, no se multiplica.",
                        "P* = R / uc: divide by the user cost, do not multiply.")
    return False, t("Recuerda P* = R / uc, con R anual y uc en decimal.",
                    "Remember P* = R / uc, with annual R and uc as a decimal.")


def _l0_g(r, s: Supuestos, precio: float, renta: float):
    r = _como_decimal(r)
    uc_imp = 12 * renta / precio
    v = s.i + s.tau + s.delta + s.gamma - uc_imp
    if _cerca(r, v, 0.0006):
        return True, ""
    if _cerca(r, uc_imp, 0.0006):
        return False, t("Ese es el costo de uso implícito en el precio, no la plusvalía. Despeja g de uc = i + τ + δ + γ − g.",
                        "That is the user cost implied by the price, not the appreciation. Solve for g in uc = i + τ + δ + γ − g.")
    if _cerca(r, s.g, 0.0006):
        return False, t("Esa es la g del caso base. La pregunta pide la g que justifica el precio observado.",
                        "That is the base-case g. The question asks for the g that justifies the observed price.")
    if _cerca(r, s.i + s.tau + s.delta + s.gamma, 0.0006):
        return False, t("Esa es la suma de costos sin plusvalía; falta restarle el costo de uso implícito R/P.",
                        "That is the sum of costs without appreciation; you still need to subtract the implied user cost R/P.")
    return False, t("Primero calcula el uc que implica el precio (renta anual entre precio) y luego despeja g.",
                    "First compute the uc the price implies (annual rent over price), then solve for g.")


def _a1_real(r, nominal: float, inflacion: float):
    v = 100 * ((1 + nominal / 100) / (1 + inflacion / 100) - 1)
    if _cerca(r, v, 0.15):
        return True, ""
    if _cerca(r, nominal + inflacion, 0.15):
        return False, t("La inflación se resta del crecimiento nominal, no se suma.",
                        "Inflation is subtracted from nominal growth, not added.")
    if _cerca(r, nominal, 0.05):
        return False, t("Esa es la variación nominal. Falta descontar la inflación.",
                        "That is the nominal change. You still need to discount inflation.")
    if _cerca(r, nominal / inflacion, 0.05):
        return False, t("Deflactar es dividir índices, (1 + nominal) / (1 + inflación), no dividir tasas.",
                        "Deflating divides indices, (1 + nominal) / (1 + inflation), not rates.")
    return False, t("Usa (1 + nominal) / (1 + inflación) − 1, con las tasas en decimal, y expresa el resultado en porcentaje.",
                    "Use (1 + nominal) / (1 + inflation) − 1, with rates as decimals, and express the result as a percentage.")


def _a1_perdidas(r, h: int, p: int):
    v = h + p - 1
    if int(round(r)) == v:
        return True, ""
    if int(round(r)) == h:
        return False, t("Además del horizonte h, la regresión necesita p − 1 rezagos previos.",
                        "Besides the horizon h, the regression needs p − 1 earlier lags.")
    if int(round(r)) == h + p:
        return False, t("Casi: el rezago y_t es la observación actual, así que solo faltan p − 1 rezagos previos.",
                        "Almost: lag y_t is the current observation, so only p − 1 earlier lags are missing.")
    return False, t("Piensa cuántos datos necesitas antes del primer y_{t+h} que puedes explicar con y_t, …, y_{t−p+1}.",
                    "Think how many data points you need before the first y_{t+h} you can explain with y_t, …, y_{t−p+1}.")


def _a3_semielast(r, coef: float):
    v = 100 * (math.exp(coef) - 1)
    if _cerca(r, v, 0.06):
        return True, ""
    if _cerca(r, coef, 0.002):
        return False, t("El coeficiente es un cambio proporcional; exprésalo en porcentaje.",
                        "The coefficient is a proportional change; express it as a percentage.")
    if _cerca(r, -v, 0.06):
        return False, t("Revisa el signo: alejarse del centro, ¿abarata o encarece?",
                        "Check the sign: does moving away from the center make housing cheaper or dearer?")
    return False, t("Con ln(precio) a la izquierda y km a la derecha, el cambio porcentual es 100 · (e^coef − 1).",
                    "With ln(price) on the left and km on the right, the percentage change is 100 · (e^coef − 1).")


def _a3_am(r, t_km: float, q: float):
    v = -t_km / q
    if _cerca(r, v, tol_rel=0.005):
        return True, ""
    if _cerca(r, -v, tol_rel=0.005):
        return False, t("Revisa el signo: el precio por m² cae al alejarse del centro.",
                        "Check the sign: the price per m² falls with distance from the center.")
    if _cerca(abs(r), t_km, tol_rel=0.005):
        return False, t("Ese es el ahorro total en vivienda. La condición es por m²: divide entre q.",
                        "That is the total housing saving. The condition is per m²: divide by q.")
    if _cerca(abs(r), t_km * q, tol_rel=0.005):
        return False, t("p'(x) = −t / q: se divide entre los m², no se multiplica.",
                        "p'(x) = −t / q: divide by the m², do not multiply.")
    return False, t("Usa la condición de Alonso–Muth, p'(x) = −t / q(x).",
                    "Use the Alonso–Muth condition, p'(x) = −t / q(x).")


CLAVES = {
    "L0-uc": (_l0_uc, ("costo de uso con los supuestos de referencia", "user cost under the reference assumptions")),
    "L0-pf": (_l0_pf, ("precio fundamental", "fundamental price")),
    "L0-g": (_l0_g, ("plusvalía implícita", "implied appreciation")),
    "A1-real": (_a1_real, ("variación real", "real change")),
    "A1-perdidas": (_a1_perdidas, ("observaciones que pierde el filtro de Hamilton", "observations Hamilton's filter loses")),
    "A3-semielast": (_a3_semielast, ("cambio porcentual por km", "percentage change per km")),
    "A3-am": (_a3_am, ("pendiente de Alonso–Muth", "Alonso–Muth slope")),
}


def comprobar(clave: str, respuesta, **contexto) -> bool | None:
    """Comprueba una respuesta del laboratorio. Devuelve True, False o None (sin respuesta)."""
    if clave not in CLAVES:
        raise KeyError(f"clave desconocida: {clave}. Disponibles: {', '.join(CLAVES)}")
    fn, (n_es, n_en) = CLAVES[clave]
    nombre = t(n_es, n_en)
    if respuesta is None:
        print(t(f"· {nombre}: escribe tu respuesta en la variable y vuelve a ejecutar la celda.",
                f"· {nombre}: write your answer in the variable and run the cell again."))
        return None
    try:
        r = float(np.asarray(respuesta, dtype=float))
    except (TypeError, ValueError):
        print(t(f"· {nombre}: la respuesta debe ser un número.", f"· {nombre}: the answer must be a number."))
        return False
    if "t" in contexto:                       # evita chocar con la función de traducción
        contexto["t_km"] = contexto.pop("t")
    ok, pista = fn(r, **contexto)
    print(f"✓ {nombre}: " + t("correcto.", "correct.") if ok else f"✗ {nombre}: {pista}")
    return ok
