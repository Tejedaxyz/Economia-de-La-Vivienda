"""Herramientas espaciales del curso (unidades A3, A5, A6).

- distancias y pesos espaciales (k vecinos, banda de distancia), estandarizados por renglón
- I de Moran con inferencia por permutaciones
- modelo SAR  y = rho W y + X b + e  por máxima verosimilitud concentrada (Ord, 1975)
- impactos directos, indirectos y totales (LeSage y Pace, 2009)
- bloques espaciales para validación cruzada (Roberts et al., 2017)

Implementación densa en NumPy: pensada para n <= ~3,000 observaciones, tamaño de laboratorio.
Para muestras grandes, usa PySAL (libpysal, spreg, esda), con la misma notación.
Derivaciones: anexo matemático, sección 9.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import optimize


def distancias(xy: np.ndarray) -> np.ndarray:
    xy = np.asarray(xy, dtype=float)
    d = xy[:, None, :] - xy[None, :, :]
    return np.sqrt((d ** 2).sum(-1))


def pesos_knn(xy: np.ndarray, k: int = 8) -> np.ndarray:
    """Matriz W de k vecinos más cercanos, diagonal cero, estandarizada por renglón."""
    D = distancias(xy)
    np.fill_diagonal(D, np.inf)
    idx = np.argsort(D, axis=1)[:, :k]
    W = np.zeros_like(D)
    np.put_along_axis(W, idx, 1.0, axis=1)
    return W / W.sum(1, keepdims=True)


def pesos_banda(xy: np.ndarray, banda: float) -> np.ndarray:
    """Vecinos dentro de `banda` (mismas unidades que xy); renglones sin vecinos quedan en cero."""
    D = distancias(xy)
    W = ((D > 0) & (D <= banda)).astype(float)
    s = W.sum(1, keepdims=True)
    return np.divide(W, s, out=np.zeros_like(W), where=s > 0)


def moran(y, W, permutaciones: int = 499, semilla: int = 1) -> dict:
    """I de Moran y pseudo valor p por permutaciones (dos colas)."""
    z = np.asarray(y, float) - np.mean(y)
    n, S0 = len(z), W.sum()
    I = n / S0 * (z @ W @ z) / (z @ z)
    rng = np.random.default_rng(semilla)
    sim = np.empty(permutaciones)
    for b in range(permutaciones):
        zp = rng.permutation(z)
        sim[b] = n / S0 * (zp @ W @ zp) / (zp @ zp)
    p = (np.sum(np.abs(sim - sim.mean()) >= abs(I - sim.mean())) + 1) / (permutaciones + 1)
    return {"I": float(I), "E[I]": -1 / (n - 1), "p": float(p)}


@dataclass
class ResultadoSAR:
    rho: float
    beta: np.ndarray
    sigma2: float
    loglik: float
    nombres: list
    impactos: pd.DataFrame

    def resumen(self) -> pd.DataFrame:
        t = self.impactos.copy()
        t.insert(0, "beta", self.beta)
        return t


def sar(y, X, W, nombres=None) -> ResultadoSAR:
    """SAR por MV concentrada. X debe incluir la constante si se desea.

    log L(rho) = -n/2 log(sigma2(rho)) + log|I - rho W|,  con |I - rho W| = prod(1 - rho w_i)
    """
    y, X = np.asarray(y, float), np.asarray(X, float)
    n, k = X.shape
    ev = np.linalg.eigvals(W).real
    XtX_inv_Xt = np.linalg.solve(X.T @ X, X.T)
    Wy = W @ y
    b0, bL = XtX_inv_Xt @ y, XtX_inv_Xt @ Wy
    e0, eL = y - X @ b0, Wy - X @ bL

    def nll(rho):
        e = e0 - rho * eL
        s2 = e @ e / n
        return n / 2 * np.log(s2) - np.sum(np.log(np.abs(1 - rho * ev)))

    lo, hi = 1 / ev.min() + 1e-6, 1 / ev.max() - 1e-6
    r = optimize.minimize_scalar(nll, bounds=(max(lo, -0.99), min(hi, 0.99)), method="bounded")
    rho = float(r.x)
    beta = b0 - rho * bL
    e = e0 - rho * eL
    s2 = float(e @ e / n)
    ll = float(-n / 2 * (np.log(2 * np.pi) + 1) - r.fun)
    # Impactos (LeSage y Pace): S_k = (I - rho W)^{-1} b_k
    M = np.linalg.inv(np.eye(n) - rho * W)
    directo = np.diag(M).mean() * beta
    total = M.sum(1).mean() * beta
    nombres = nombres or [f"x{j}" for j in range(k)]
    imp = pd.DataFrame({"directo": directo, "indirecto": total - directo, "total": total}, index=nombres)
    return ResultadoSAR(rho, beta, s2, ll, nombres, imp)


def bloques(xy: np.ndarray, tam: float, k: int = 5, semilla: int = 0) -> np.ndarray:
    """Asigna cada punto a uno de k pliegues según la celda cuadrada de lado `tam` que lo contiene.

    Validación espacial por bloques: el pliegue de prueba no comparte celdas con el de
    entrenamiento, de modo que la autocorrelación espacial no infla el desempeño fuera de muestra.
    """
    xy = np.asarray(xy, float)
    celda = np.floor(xy / tam).astype(int)
    ids = pd.Series(list(map(tuple, celda))).astype(str)
    unicas = ids.unique()
    rng = np.random.default_rng(semilla)
    asign = dict(zip(unicas, rng.permutation(np.arange(len(unicas)) % k)))
    return ids.map(asign).to_numpy()
