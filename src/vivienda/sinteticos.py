"""Datos SINTÉTICOS de práctica.

Sirven para que el código, las pruebas y la integración continua corran sin conexión ni tokens.
Son deterministas (semilla fija) y tienen forma razonable (tendencia, ciclo, ruido), pero NO
representan ninguna serie real: cada figura que los usa lo dice en su título y cada ficha lleva
`sintetico: True`. Nunca escribas una conclusión con ellos.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

SEMILLA = 20270101
TRIM = pd.date_range("2005-01-01", "2026-07-01", freq="QS")
MES = pd.date_range("2005-01-01", "2026-10-01", freq="MS")


def _ar2(n, rng, phi1=1.4, phi2=-0.5, sd=0.01):
    e = rng.normal(0, sd, n + 50)
    x = np.zeros(n + 50)
    for t in range(2, n + 50):
        x[t] = phi1 * x[t - 1] + phi2 * x[t - 2] + e[t]
    return x[50:]


def _indice(idx, crec_anual, rng, ppa, amp=1.0, ruido=0.004):
    n = len(idx)
    t = np.arange(n) / ppa
    log = np.log(100) + np.log1p(crec_anual) * t + amp * _ar2(n, rng) + rng.normal(0, ruido, n)
    return pd.Series(np.exp(log - log[0] + np.log(100)), index=idx)


def generar() -> dict[str, pd.Series]:
    rng = np.random.default_rng(SEMILLA)
    s: dict[str, pd.Series] = {}
    # Inflación e índices de precios al consumidor
    infl_mx = 0.04 + 0.012 * np.sin(np.arange(len(MES)) / 30) + rng.normal(0, 0.002, len(MES))
    s["banxico_inpc"] = pd.Series(100 * np.cumprod(1 + infl_mx / 12), index=MES)
    s["bcb_ipca"] = pd.Series(100 * (0.055 / 12 + rng.normal(0, 0.0025, len(MES))), index=MES)
    # Tasas: una trayectoria suave de política y diferenciales
    k = np.arange(len(MES))
    pol = 6.5 + 2.2 * np.sin(k / 38) + 1.4 * np.sin(k / 13 + 1) + rng.normal(0, 0.05, len(MES))
    pol = np.round(np.clip(pol, 3.0, 11.5) * 4) / 4
    s["banxico_tasa_objetivo"] = pd.Series(pol, index=MES)
    s["banxico_tiie28"] = pd.Series(pol + 0.25 + rng.normal(0, 0.03, len(MES)), index=MES)
    hip = 10.5 + 0.35 * (pol - pol.mean()) + rng.normal(0, 0.08, len(MES))
    s["banxico_tasa_hipotecaria"] = pd.Series(hip, index=MES).rolling(6, min_periods=1).mean()
    # Índices de vivienda: tres métodos, tres países
    s["shf_ipv_nacional"] = _indice(TRIM, 0.065, rng, 4, amp=1.2)
    s["dane_ipvn"] = _indice(TRIM, 0.07, rng, 4, amp=1.5)
    s["bis_rpp_mx"] = (s["shf_ipv_nacional"] / s["banxico_inpc"].resample("QS").mean()
                       .reindex(TRIM).to_numpy() * 100)
    s["bcb_ivgr"] = _indice(MES, 0.08, rng, 12, amp=2.0, ruido=0.003)
    s["fipezap_venda"] = _indice(MES, 0.06, rng, 12, amp=1.6, ruido=0.002)
    for k_, v in s.items():
        v.name = k_
        v.index.name = "fecha"
    return s


def escribir(carpeta) -> list[str]:
    """Escribe un CSV por serie en `carpeta`. Devuelve los nombres escritos."""
    from pathlib import Path

    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    nombres = []
    for k, v in generar().items():
        v.round(6).to_frame("valor").to_csv(carpeta / f"{k}.csv")
        nombres.append(k)
    return nombres
