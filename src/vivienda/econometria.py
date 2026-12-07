"""Estimadores del curso con la notación de las diapositivas y del anexo matemático.

- proyecciones_locales  Jordà (2005): beta_h de y_{t+h} - y_{t-1} sobre el choque, con HAC
- dml_plr               Chernozhukov et al. (2018): modelo parcialmente lineal con ajuste cruzado
- did_escalonado        estimador de cohortes "limpias": compara cada cohorte tratada contra
                        unidades aún no tratadas (en el espíritu de Callaway y Sant'Anna, 2021)
- rd_local              regresión discontinua lineal local con kernel triangular

Para investigación, las versiones completas están en pyfixest, DoubleML, rdrobust y puremacro;
aquí se implementan de forma transparente para que el laboratorio muestre el mecanismo.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm


def proyecciones_locales(y: pd.Series, choque: pd.Series, H: int = 12, rezagos: int = 2,
                         controles: pd.DataFrame | None = None, acumulada: bool = True) -> pd.DataFrame:
    """IRF por proyecciones locales con errores Newey-West (rezago h+1).

    acumulada=True: variable dependiente y_{t+h} - y_{t-1} (respuesta acumulada en niveles/logs).
    """
    df = pd.DataFrame({"y": y, "s": choque}).dropna()
    for j in range(1, rezagos + 1):
        df[f"y_l{j}"] = df["y"].diff().shift(j) if acumulada else df["y"].shift(j)
        df[f"s_l{j}"] = df["s"].shift(j)
    if controles is not None:
        df = df.join(controles)
    filas = []
    for h in range(H + 1):
        dep = (df["y"].shift(-h) - df["y"].shift(1)) if acumulada else df["y"].shift(-h)
        d = df.assign(dep=dep).dropna()
        X = sm.add_constant(d.drop(columns=["y", "dep"]))
        m = sm.OLS(d["dep"], X).fit(cov_type="HAC", cov_kwds={"maxlags": h + 1})
        filas.append({"h": h, "beta": m.params["s"], "ee": m.bse["s"], "n": int(m.nobs)})
    out = pd.DataFrame(filas).set_index("h")
    out["li90"], out["ls90"] = out["beta"] - 1.645 * out["ee"], out["beta"] + 1.645 * out["ee"]
    return out


def dml_plr(y, d, X, modelo_y, modelo_d, pliegues=None, k: int = 5, semilla: int = 0) -> dict:
    """theta en  y = theta d + g(X) + u,  d = m(X) + v  con residuos de ajuste cruzado.

    `pliegues`: arreglo de etiquetas de pliegue (p. ej. bloques espaciales); si es None, aleatorio.
    Devuelve theta, error estándar robusto y los residuos.
    """
    from sklearn.base import clone

    y, d, X = np.asarray(y, float), np.asarray(d, float), np.asarray(X, float)
    n = len(y)
    if pliegues is None:
        pliegues = np.random.default_rng(semilla).permutation(np.arange(n) % k)
    ry, rd = np.empty(n), np.empty(n)
    for f in np.unique(pliegues):
        te, tr = pliegues == f, pliegues != f
        ry[te] = y[te] - clone(modelo_y).fit(X[tr], y[tr]).predict(X[te])
        rd[te] = d[te] - clone(modelo_d).fit(X[tr], d[tr]).predict(X[te])
    theta = (rd @ ry) / (rd @ rd)
    psi = (ry - theta * rd) * rd
    ee = np.sqrt(np.mean(psi ** 2) / np.mean(rd ** 2) ** 2 / n)
    return {"theta": float(theta), "ee": float(ee), "res_y": ry, "res_d": rd}


def did_escalonado(df: pd.DataFrame, y: str, unidad: str, tiempo: str, cohorte: str) -> pd.DataFrame:
    """ATT(g, t) por cohorte con controles aún-no-tratados y su promedio por tiempo de exposición.

    `cohorte`: primer periodo tratado de la unidad (NaN o inf si nunca se trata).
    """
    d = df[[y, unidad, tiempo, cohorte]].copy()
    d[cohorte] = d[cohorte].fillna(np.inf)
    filas = []
    for g in sorted(c for c in d[cohorte].unique() if np.isfinite(c)):
        base = g - 1
        for t in sorted(d[tiempo].unique()):
            if t == base:
                continue
            ctrl = d[(d[cohorte] > max(t, base))]
            trat = d[d[cohorte] == g]

            def cambio(x):
                a = x[x[tiempo] == t].set_index(unidad)[y]
                b = x[x[tiempo] == base].set_index(unidad)[y]
                return (a - b).dropna().mean()

            if ctrl[unidad].nunique() == 0:
                continue
            filas.append({"cohorte": g, "t": t, "e": t - g, "att": cambio(trat) - cambio(ctrl),
                          "n_trat": trat[unidad].nunique()})
    att = pd.DataFrame(filas)
    por_e = att.groupby("e").apply(lambda z: np.average(z["att"], weights=z["n_trat"]),
                                   include_groups=False).rename("att").to_frame()
    return por_e


def rd_local(x, y, c: float = 0.0, h: float | None = None) -> dict:
    """RD nítida lineal local, kernel triangular. h por defecto: regla simple 1.06 sd n^(-1/5)."""
    x, y = np.asarray(x, float) - c, np.asarray(y, float)
    h = h or 1.06 * np.std(x) * len(x) ** (-1 / 5) * 2
    w = np.clip(1 - np.abs(x) / h, 0, None)
    m = w > 0
    D = (x >= 0).astype(float)
    X = sm.add_constant(np.column_stack([D, x, D * x])[m])
    r = sm.WLS(y[m], X, weights=w[m]).fit(cov_type="HC1")
    return {"efecto": float(r.params[1]), "ee": float(r.bse[1]), "h": float(h), "n": int(m.sum())}
