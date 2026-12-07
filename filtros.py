"""Separación tendencia-ciclo.

Hamilton (2018), "Why You Should Never Use the Hodrick-Prescott Filter", REStat 100(5).
El ciclo es el residuo de proyectar y_{t+h} sobre una constante y (y_t, ..., y_{t-p+1}):

    y_{t+h} = b0 + b1 y_t + ... + bp y_{t-p+1} + v_{t+h}

Recomendación de Hamilton: h = 2 años (h=8 trimestral, h=24 mensual), p = 4 (trimestral)
o p = 12 (mensual). El filtro es de un solo lado: no usa información futura para fechar el ciclo
de t+h, pero pierde las primeras h+p-1 observaciones.

HP se incluye para comparar (lambda=1600 trimestral, 129600 mensual, Ravn-Uhlig).
Ambas funciones devuelven DataFrame con columnas `tendencia` y `ciclo`, alineadas al índice de y.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

H_DEFECTO = {"Q": 8, "M": 24, "A": 2}
P_DEFECTO = {"Q": 4, "M": 12, "A": 1}
LAMBDA_HP = {"Q": 1600.0, "M": 129600.0, "A": 6.25}


def _frecuencia(y: pd.Series) -> str:
    f = pd.infer_freq(y.index) if isinstance(y.index, pd.DatetimeIndex) and len(y) > 2 else None
    if f is None:
        return "Q"
    f = f.upper()
    if f.startswith("Q"):
        return "Q"
    if f.startswith("M") or f.startswith("MS"):
        return "M"
    if f.startswith("A") or f.startswith("Y"):
        return "A"
    return "Q"


def hamilton(y: pd.Series, h: int | None = None, p: int | None = None) -> pd.DataFrame:
    """Filtro de regresión de Hamilton (2018). y debe estar en logaritmos si es un índice."""
    y = pd.Series(y, dtype=float).dropna()
    fr = _frecuencia(y)
    h = H_DEFECTO[fr] if h is None else int(h)
    p = P_DEFECTO[fr] if p is None else int(p)
    if len(y) < h + p + 10:
        raise ValueError(f"Serie demasiado corta para h={h}, p={p}: {len(y)} observaciones")
    v = y.to_numpy()
    n = len(v)
    filas = range(p - 1, n - h)
    X = np.column_stack([np.ones(len(filas))] + [v[[t - j for t in filas]] for j in range(p)])
    Y = v[[t + h for t in filas]]
    beta, *_ = np.linalg.lstsq(X, Y, rcond=None)
    ajuste = X @ beta
    idx = y.index[[t + h for t in filas]]
    out = pd.DataFrame({"tendencia": ajuste, "ciclo": Y - ajuste}, index=idx)
    out.attrs.update(metodo="Hamilton", h=h, p=p, coeficientes=beta.tolist())
    return out.reindex(y.index)


def hp(y: pd.Series, lamb: float | None = None) -> pd.DataFrame:
    """Filtro Hodrick-Prescott de dos lados (solo para comparar con Hamilton)."""
    from statsmodels.tsa.filters.hp_filter import hpfilter

    y = pd.Series(y, dtype=float).dropna()
    lamb = LAMBDA_HP[_frecuencia(y)] if lamb is None else float(lamb)
    ciclo, tend = hpfilter(y, lamb=lamb)
    out = pd.DataFrame({"tendencia": tend, "ciclo": ciclo}, index=y.index)
    out.attrs.update(metodo="HP", lamb=lamb)
    return out
