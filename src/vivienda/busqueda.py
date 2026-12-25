"""Modelos de búsqueda de la unidad B6: tenencia, movilidad y desempleo.

Resuelve los tres modelos de los capítulos 7 a 9 de *Lecciones de Economía de la Vivienda y del
Trabajo*. Derivaciones: anexo matemático, sección 16.

    reserva               aceptación de empleos (salario, distancia) con costo de mudarse K
    anclaje               pérdida por renunciar a una hipoteca con tasa menor que la vigente
    mercado_vivienda      búsqueda en equilibrio en el mercado de vivienda
    tenencia_desempleo    tasa de propiedad y desempleo con libre entrada de vacantes

Los valores por omisión son ilustrativos; no reproducen a ningún país.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq


def reserva(K: float, b: float = 0.4, lam: float = 0.5, r: float = 0.004, delta: float = 0.02,
            t: float = 1.2, w_max: float = 2.0, m: int = 4000) -> dict:
    """Salario neto de reserva y salida del desempleo con w ~ U[0, w_max], x ~ U[0, 1].

    omega = b + lam/(r+delta) E max{w - min(t x, (r+delta) K) - omega, 0}
    Tasas mensuales; K en unidades del salario medio mensual.
    """
    x = (np.arange(m) + 0.5) / m
    costo = np.minimum(t * x, (r + delta) * K)

    def exceso(o):   # la integral sobre w es exacta; la de x, por punto medio
        return b + lam / (r + delta) * (np.clip(w_max - costo - o, 0, None) ** 2).mean() / (2 * w_max) - o

    omega = brentq(exceso, 0, w_max)
    acepta = np.clip(w_max - costo - omega, 0, None) / w_max
    salida = lam * acepta.mean()
    return {"omega": omega, "acepta_cerca": acepta[x < 0.25].mean(), "acepta_lejos": acepta[x > 0.75].mean(),
            "tasa_salida": salida, "desempleo": delta / (delta + salida), "x_mudanza": (r + delta) * K / t}


def anclaje(i0: float, i1: float, anios: float) -> float:
    """Fracción del saldo que se pierde al cambiar una hipoteca a tasa i0 por otra a tasa i1."""
    def pago(i):
        return i / (1 - (1 + i) ** -anios)
    return 1 - pago(i0) / pago(i1)


def mercado_vivienda(z: float = 1.0, c: float = 0.2, k: float = 10.0, r: float = 0.05, mu: float = 0.08,
                     beta: float = 0.5, eta: float = 0.5, M: float = 2.0) -> dict:
    """Equilibrio de búsqueda con libre entrada de constructores. theta = compradores por vivienda en venta.

    Contactos M B^(1-eta) v^eta; precio p = k + (r k + c)/q(theta). Tasas anuales.
    """
    if z <= r * k:
        raise ValueError("no hay equilibrio: se requiere z > r k")

    def q(th):
        return M * th ** (1 - eta)

    def f(th):
        return M * th ** -eta

    theta = brentq(lambda th: beta * q(th) * (z + c) / (r + mu + (1 - beta) * f(th) + beta * q(th)) - (r * k + c),
                   1e-10, 1e8)
    B = mu / (mu + f(theta))
    v = B / theta
    return {"theta": theta, "meses_venta": 12 / q(theta), "precio": k + (r * k + c) / q(theta),
            "vacancia": v / (1 - B + v), "compradores": B}


def tenencia_desempleo(o: float, phi: float = 0.35, xi: float = 1.25, y: float = 1.0, z: float = 0.6,
                       r: float = 0.004, delta: float = 0.02, beta: float = 0.5, gamma0: float = 0.35,
                       M: float = 0.5) -> dict:
    """Desempleo de inquilinos, propietarios y total cuando una fracción `o` es propietaria.

    Los propietarios rechazan empleos lejanos (fracción phi) y buscan cerca con intensidad xi:
    h_r = f(theta), h_o = xi (1 - phi) f(theta). Las vacantes entran hasta que
    gamma0/q(theta) = (1 - phi o) [(1 - beta)(y - z) - beta gamma0 theta]/(r + delta).
    """
    a = 1 - phi * o

    def entrada(th):
        return a * ((1 - beta) * (y - z) - beta * gamma0 * th) - gamma0 * (r + delta) * th ** 0.5 / M

    theta = brentq(entrada, 1e-12, 1e6)
    f = M * theta ** 0.5
    u_inq = delta / (delta + f)
    u_prop = delta / (delta + xi * (1 - phi) * f)
    return {"theta": theta, "inquilinos": u_inq, "propietarios": u_prop, "total": (1 - o) * u_inq + o * u_prop}
