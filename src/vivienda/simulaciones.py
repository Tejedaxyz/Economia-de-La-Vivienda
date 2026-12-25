"""Mundos SIMULADOS para los laboratorios A3–B6.

Cada función genera datos a partir del modelo de la unidad, con parámetros verdaderos conocidos.
Sirven para una cosa: comprobar que un estimador recupera lo que debe antes de aplicarlo a datos
reales. Todo DataFrame lleva `attrs["sintetico"] = True` y `attrs["verdad"]` con los parámetros
que el laboratorio debe recuperar. Nunca se usan para conclusiones sobre México o la región.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _marcar(df: pd.DataFrame, **verdad) -> pd.DataFrame:
    df.attrs["sintetico"] = True
    df.attrs["verdad"] = verdad
    return df


# ------------------------------------------------------------------ A3 · A5 · A6  ciudad
def ciudad(n: int = 1500, rho: float = 0.35, semilla: int = 11) -> pd.DataFrame:
    """Ciudad monocéntrica con un subcentro, un parque metropolitano y derrames de precio (SAR).

    log p = X b + rho W log p + e  (W: 8 vecinos más cercanos)
    Gradiente al centro, prima por cercanía al parque, exp(-d/2), y características hedónicas.
    En `attrs["verdad"]` están los b estructurales; el impacto total es b / (1 - rho).
    """
    from .espacial import pesos_knn

    rng = np.random.default_rng(semilla)
    r = 14 * np.sqrt(rng.uniform(0, 1, n))           # más densidad cerca del centro
    a = rng.uniform(0, 2 * np.pi, n)
    x, y = r * np.cos(a), r * np.sin(a)
    sub, parque = np.array([6.0, -4.0]), np.array([-3.0, 3.0])
    d_cbd = np.hypot(x, y)
    d_sub = np.hypot(x - sub[0], y - sub[1])
    d_par = np.hypot(x - parque[0], y - parque[1])
    m2 = np.exp(rng.normal(np.log(75) + 0.02 * d_cbd, 0.35))
    rec = np.clip(np.round(m2 / 30 + rng.normal(0, 0.6, n)), 1, 5)
    ant = rng.integers(0, 45, n)
    # Parámetros ESTRUCTURALES b del SAR; el efecto total de x_k es b_k / (1 - rho)
    verdad = {"gradiente_cbd": -0.03, "gradiente_sub": -0.015, "prima_parque": 0.10,
              "elast_m2": 0.55, "recamara": 0.02, "antiguedad": -0.004, "rho": rho}
    resto = (verdad["elast_m2"] * np.log(m2) + verdad["recamara"] * rec
             + verdad["antiguedad"] * ant + verdad["gradiente_cbd"] * d_cbd
             + verdad["gradiente_sub"] * np.minimum(d_sub, 8)
             + verdad["prima_parque"] * np.exp(-d_par / 2))
    verdad["constante"] = float(14.2 * (1 - rho) - resto.mean())   # log precio medio ~ 14.2
    Xb = verdad["constante"] + resto
    W = pesos_knn(np.column_stack([x, y]), 8)
    e = rng.normal(0, 0.10, n)
    lp = np.linalg.solve(np.eye(n) - rho * W, Xb + e)
    df = pd.DataFrame({"x": x, "y": y, "dist_cbd": d_cbd, "dist_sub": d_sub, "dist_parque": d_par,
                       "m2": m2, "recamaras": rec, "antiguedad": ant, "log_precio": lp})
    df["precio"] = np.exp(df["log_precio"])
    df["precio_m2"] = df["precio"] / df["m2"]
    return _marcar(df, **verdad)


def linea_transporte(n_colonias: int = 240, semilla: int = 12) -> pd.DataFrame:
    """Panel anual 2014–2025 de índices de precio por colonia; estaciones abren en 2018, 2020 y 2022.

    Efecto verdadero: +6% a 0 km, decae con exp(-d/0.8); dinámico, crece 2 pp por año 3 años.
    Colonias a <= 1.2 km de su estación son tratadas en el año de apertura.
    """
    rng = np.random.default_rng(semilla)
    est = pd.DataFrame({"x": [-6, -2, 2, 6, 10], "y": [0, 0.5, 0, -0.5, 0],
                        "apertura": [2018, 2018, 2020, 2020, 2022]})
    cx, cy = rng.uniform(-8, 12, n_colonias), rng.uniform(-4, 4, n_colonias)
    D = np.hypot(cx[:, None] - est["x"].to_numpy(), cy[:, None] - est["y"].to_numpy())
    j = D.argmin(1)
    dist = D[np.arange(n_colonias), j]
    cohorte = np.where(dist <= 1.2, est["apertura"].to_numpy()[j], np.nan)
    anios = np.arange(2014, 2026)
    tend = rng.normal(0.05, 0.01, n_colonias)
    fe = rng.normal(0, 0.15, n_colonias)
    filas = []
    for t in anios:
        exp = np.where(np.isfinite(cohorte) & (t >= cohorte), np.minimum(t - cohorte + 1, 3), 0)
        efecto = (0.06 + 0.02 * (exp - 1)) * (exp > 0) * np.exp(-dist / 0.8)
        lp = 4.6 + fe + tend * (t - 2014) + efecto + rng.normal(0, 0.02, n_colonias)
        filas.append(pd.DataFrame({"colonia": np.arange(n_colonias), "anio": t, "log_ipv": lp,
                                   "dist_estacion": dist, "cohorte": cohorte, "x": cx, "y": cy}))
    return _marcar(pd.concat(filas, ignore_index=True),
                   efecto_0km_1er_anio=0.06, incremento_anual=0.02, decaimiento_km=0.8)


# ------------------------------------------------------------------ A4  oferta municipal
def municipios(n: int = 500, semilla: int = 13) -> pd.DataFrame:
    """Saiz (2010) simulado: la elasticidad de oferta cae con pendiente, agua y regulación.

    Un choque de demanda d se reparte entre precio y cantidad:
        dlnP = d / (eps_D + eps_S),   dlnQ = eps_S dlnP,   eps_D = 0.7
    La regulación es endógena: responde al precio inicial (votantes propietarios).
    """
    rng = np.random.default_rng(semilla)
    pend = rng.beta(2, 5, n) * 40                      # % de suelo con pendiente > 15%
    agua = rng.beta(1.5, 8, n) * 60                    # % de radio de 50 km cubierto por agua
    p0 = rng.normal(0, 0.3, n)
    regul = 0.8 * p0 + rng.normal(0, 1, n)             # índice estandarizado
    eps_s = np.exp(1.1 - 0.025 * pend - 0.012 * agua - 0.25 * regul)
    eps_d = 0.7
    d = rng.normal(0.25, 0.10, n)                      # choque de demanda (log) en la década
    dlnp = d / (eps_d + eps_s) + rng.normal(0, 0.02, n)
    dlnq = eps_s * dlnp + rng.normal(0, 0.02, n)
    df = pd.DataFrame({"pendiente": pend, "agua": agua, "regulacion": regul, "log_p0": p0,
                       "choque_demanda": d, "dlnP": dlnp, "dlnQ": dlnq, "eps_S_verdadera": eps_s})
    return _marcar(df, eps_D=eps_d, b_pendiente=-0.025, b_agua=-0.012, b_regulacion=-0.25)


# ------------------------------------------------------------------ B1  hipotecas
def hipotecas(n: int = 20000, anios: int = 8, semilla: int = 14) -> pd.DataFrame:
    """Impago con doble disparador (capital negativo + choque de liquidez) y un umbral estratégico.

    Precio de la vivienda: paseo aleatorio geométrico por región (deriva y volatilidad propias).
    Crédito INFONAVIT: descuento por nómina, el choque de liquidez relevante es perder el empleo formal.
    """
    rng = np.random.default_rng(semilla)
    region = rng.integers(0, 4, n)
    mu = np.array([0.04, 0.02, 0.0, -0.02])[region]
    sig = np.array([0.06, 0.08, 0.10, 0.12])[region]
    tipo = rng.choice(["INFONAVIT", "banca"], n, p=[0.65, 0.35])
    ltv0 = np.where(tipo == "INFONAVIT", rng.uniform(0.85, 0.97, n), rng.uniform(0.6, 0.9, n))
    tasa = np.where(tipo == "INFONAVIT", 0.10, 0.11) + rng.normal(0, 0.005, n)
    plazo = 20
    pago = tasa / (1 - (1 + tasa) ** -plazo)            # pago anual por peso prestado
    saldo, precio = ltv0.copy(), np.ones(n)
    p_shock = np.where(tipo == "INFONAVIT", 0.06, 0.04)
    estrategico = rng.uniform(0.25, 0.45, n)           # capital negativo que dispara impago sin choque
    impago, anio_imp, min_eq = np.zeros(n, bool), np.full(n, np.nan), np.ones(n)
    for t in range(1, anios + 1):
        precio *= np.exp(mu - sig ** 2 / 2 + sig * rng.normal(0, 1, n))
        saldo = np.maximum(saldo * (1 + tasa) - pago * ltv0, 0)
        eq = (precio - saldo) / precio
        min_eq = np.minimum(min_eq, eq)
        shock = rng.uniform(0, 1, n) < p_shock
        nuevo = (~impago) & (((eq < 0) & shock) | (eq < -estrategico))
        impago |= nuevo
        anio_imp[nuevo] = t
    df = pd.DataFrame({"region": region, "tipo": tipo, "ltv0": ltv0, "tasa": tasa, "impago": impago,
                       "anio_impago": anio_imp, "capital_min": min_eq})
    return _marcar(df, deriva=[0.04, 0.02, 0.0, -0.02], volatilidad=[0.06, 0.08, 0.10, 0.12])


# ------------------------------------------------------------------ B2  macro
def macro_vivienda(T: int = 360, semilla: int = 15) -> pd.DataFrame:
    """Mensual: choque monetario sorpresa s_t, tasa hipotecaria y log precio real de vivienda.

    Respuesta verdadera del precio a un choque de 100 pb: joroba negativa, mínimo ~ -2.4% a 18 meses.
    """
    rng = np.random.default_rng(semilla)
    s = rng.normal(0, 0.25, T)                                   # sorpresas (pp)
    h = np.arange(0, 49)
    irf = -0.024 * (h / 18) * np.exp(1 - h / 18)                 # por 1 pp
    p = np.zeros(T)
    ruido = np.cumsum(rng.normal(0.002, 0.003, T))
    for t in range(T):
        p[t] = ruido[t] + sum(irf[k] * s[t - k] for k in range(min(t + 1, len(irf))))
    hip = 10 + np.convolve(s, 0.6 * 0.95 ** np.arange(36))[:T] + rng.normal(0, 0.05, T)
    idx = pd.date_range("1996-01-01", periods=T, freq="MS")
    df = pd.DataFrame({"sorpresa": s, "tasa_hipotecaria": hip, "log_precio_real": p}, index=idx)
    return _marcar(df, irf_precio=irf.tolist())


# ------------------------------------------------------------------ B3  localización de vivienda social
def accesibilidad(n_sitios: int = 60, semilla: int = 16) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Empleos concentrados en centro y subcentros; sitios candidatos donde el suelo es barato.

    Accesibilidad gravitacional A_j = sum_k E_k exp(-beta * t_jk), beta = 0.06 por minuto.
    Devuelve (sitios, empleos).
    """
    rng = np.random.default_rng(semilla)
    centros = np.array([[0, 0, 0.5], [7, -3, 0.25], [-5, 6, 0.15], [10, 8, 0.10]])
    k = rng.choice(len(centros), 4000, p=centros[:, 2] / centros[:, 2].sum())
    ex = centros[k, 0] + rng.normal(0, 1.5, 4000)
    ey = centros[k, 1] + rng.normal(0, 1.5, 4000)
    empleos = pd.DataFrame({"x": ex, "y": ey, "empleos": rng.integers(5, 60, 4000)})
    r = rng.uniform(5, 28, n_sitios)
    a = rng.uniform(0, 2 * np.pi, n_sitios)
    sx, sy = r * np.cos(a), r * np.sin(a)
    t = np.hypot(sx[:, None] - ex, sy[:, None] - ey) * 2.4 + 10      # minutos
    A = (np.exp(-0.06 * t) * empleos["empleos"].to_numpy()).sum(1)
    suelo = 4500 * np.exp(-0.07 * r) * rng.lognormal(0, 0.2, n_sitios)
    sitios = pd.DataFrame({"sitio": np.arange(n_sitios), "x": sx, "y": sy, "dist_cbd": r,
                           "minutos_cbd": np.hypot(sx, sy) * 2.4 + 10, "accesibilidad": A,
                           "suelo_m2": suelo, "capacidad": rng.integers(300, 2500, n_sitios)})
    return _marcar(sitios, beta=0.06), _marcar(empleos)


# ------------------------------------------------------------------ B4  titulación
def titulacion(n: int = 4000, semilla: int = 17) -> pd.DataFrame:
    """Elegibilidad por fecha de asentamiento anterior a un corte (RD nítida en `anio_asentamiento`).

    Efectos verdaderos del título: +7 horas semanales de trabajo fuera de casa (Field, 2007)
    y +0.15 d.e. en inversión en la vivienda.
    """
    rng = np.random.default_rng(semilla)
    anio = rng.uniform(1990, 2010, n)
    elegible = anio < 2000
    hogar = rng.normal(0, 1, n)
    horas = 32 + 0.3 * (anio - 2000) + 3 * hogar + 7 * elegible + rng.normal(0, 8, n)
    inv = 0.02 * (anio - 2000) + 0.3 * hogar + 0.15 * elegible + rng.normal(0, 1, n)
    df = pd.DataFrame({"anio_asentamiento": anio, "titulado": elegible.astype(int),
                       "horas_fuera": horas, "inversion_vivienda": inv})
    return _marcar(df, efecto_horas=7.0, efecto_inversion=0.15, corte=2000)


# ------------------------------------------------------------------ B5  renta de corto plazo
def renta_corta(n_colonias: int = 160, semilla: int = 18) -> pd.DataFrame:
    """Panel anual 2014–2025: anuncios de renta corta y renta de largo plazo por colonia.

    Instrumento tipo Barron, Kung y Proserpio (2021): atractivo turístico x interés global G_t.
    Hay un choque de demanda local no observado que mueve anuncios y rentas (sesgo de MCO).
    Efecto verdadero: +1 pp en la proporción de anuncios -> +0.4% en la renta.
    """
    rng = np.random.default_rng(semilla)
    turismo = rng.beta(2, 5, n_colonias)
    anios = np.arange(2014, 2026)
    G = np.linspace(0.1, 1.0, len(anios)) ** 1.5
    fe = rng.normal(0, 0.2, n_colonias)
    filas = []
    for i, t in enumerate(anios):
        u = rng.normal(0, 0.02, n_colonias)                       # demanda local
        share = np.clip(8 * turismo * G[i] + 40 * u + rng.normal(0, 0.3, n_colonias), 0, None)
        lr = 8.5 + fe + 0.04 * i + 0.004 * share + 0.8 * u + rng.normal(0, 0.01, n_colonias)
        filas.append(pd.DataFrame({"colonia": np.arange(n_colonias), "anio": t,
                                   "pct_anuncios": share, "log_renta": lr,
                                   "turismo": turismo, "interes_global": G[i]}))
    return _marcar(pd.concat(filas, ignore_index=True), efecto=0.004)


def ciudad_avm(n: int = 2000, semilla: int = 21) -> pd.DataFrame:
    """Ciudad para valuación automática (A5): agrega a `ciudad` dos ingredientes realistas.

    1. `calidad` de barrio no observada: un campo espacial suave (suma de 40 núcleos gaussianos
       de ~1.2 km), que hace que vecinos cercanos se parezcan más de lo que explican sus
       características. Es lo que vuelve optimista a la validación cruzada aleatoria.
    2. `remodelada`: tratamiento a nivel vivienda, más probable en barrios de mejor calidad y en
       viviendas antiguas (confusión no lineal). Efecto verdadero sobre el log precio: +0.06.
    """
    c = ciudad(n=n, semilla=semilla)
    rng = np.random.default_rng(semilla + 100)
    cx, cy = rng.uniform(-14, 14, 40), rng.uniform(-14, 14, 40)
    amp = rng.normal(0, 0.16, 40)
    calidad = (amp * np.exp(-((c.x.to_numpy()[:, None] - cx) ** 2 + (c.y.to_numpy()[:, None] - cy) ** 2)
                            / (2 * 1.2 ** 2))).sum(1)
    z = -0.8 + 5 * calidad + 0.04 * (c.antiguedad - 22) + 0.0004 * (c.antiguedad - 22) ** 2
    remod = rng.uniform(0, 1, n) < 1 / (1 + np.exp(-z))
    c = c.assign(calidad_no_observada=calidad, remodelada=remod.astype(int))
    c["log_precio"] = c.log_precio + calidad + 0.06 * c.remodelada
    c["precio"] = np.exp(c.log_precio)
    c["precio_m2"] = c.precio / c.m2
    verdad = dict(c.attrs.get("verdad", {}))
    verdad["efecto_remodelacion"] = 0.06
    return _marcar(c, **verdad)


# ------------------------------------------------------------------ B6  búsqueda, movilidad y desempleo
def busqueda_empleo(n: int = 6000, K_inq: float = 5.0, K_prop: float = 30.0, meses: float = 24.0,
                    semilla: int = 19) -> pd.DataFrame:
    """Personas desempleadas que reciben ofertas (salario, distancia) y aceptan con la regla óptima.

    Inquilinos y propietarios enfrentan la misma distribución de ofertas; solo difiere el costo de
    mudarse K. Se observan duración (censurada a `meses`), salario, distancia y si hubo mudanza.
    """
    from .busqueda import reserva

    rng = np.random.default_rng(semilla)
    lam, r, delta, t = 0.5, 0.004, 0.02, 1.2
    prop = rng.uniform(0, 1, n) < 0.5
    sol = {False: reserva(K_inq), True: reserva(K_prop)}
    omega = np.where(prop, sol[True]["omega"], sol[False]["omega"])
    kf = (r + delta) * np.where(prop, K_prop, K_inq)
    dur, w, x = np.zeros(n), np.full(n, np.nan), np.full(n, np.nan)
    busca = np.arange(n)
    while len(busca):
        dur[busca] += rng.exponential(1 / lam, len(busca))
        wo, xo = rng.uniform(0, 2, len(busca)), rng.uniform(0, 1, len(busca))
        ok = (wo - np.minimum(t * xo, kf[busca]) >= omega[busca]) & (dur[busca] <= meses)
        w[busca[ok]], x[busca[ok]] = wo[ok], xo[ok]
        busca = busca[~ok & (dur[busca] <= meses)]
    df = pd.DataFrame({"propietario": prop.astype(int), "meses": np.minimum(dur, meses),
                       "encontro": (~np.isnan(w)).astype(int), "salario": w, "distancia": x,
                       "se_muda": np.where(np.isnan(w), np.nan, t * x > kf)})
    return _marcar(df, salida_inquilinos=float(sol[False]["tasa_salida"]),
                   salida_propietarios=float(sol[True]["tasa_salida"]),
                   omega_inquilinos=sol[False]["omega"], omega_propietarios=sol[True]["omega"],
                   K_inquilinos=K_inq, K_propietarios=K_prop, t=t, r_mas_delta=r + delta)


# Poder de negociación muy bajo y vacantes caras: así la externalidad de vacantes es visible. Con los
# valores por omisión de `tenencia_desempleo` (los del libro) es casi nula.
PARAMETROS_REGIONES = dict(phi=0.5, xi=2.2, beta=0.05, gamma0=3.0, M=0.4)


def regiones_tenencia(n: int = 400, semilla: int = 20) -> pd.DataFrame:
    """Regiones con distinta tasa de propiedad; el desempleo sale del equilibrio con libre entrada.

    La productividad no observada baja la propiedad y el desempleo a la vez: MCO entre regiones está
    sesgado. `historia_titulacion` mueve la propiedad y no afecta al desempleo por otra vía (instrumento).
    Los parámetros se eligieron para que el efecto micro (propietario contra inquilino en la misma
    región) y el macro (más propietarios en la región) tengan signos opuestos.
    """
    from .busqueda import tenencia_desempleo

    rng = np.random.default_rng(semilla)
    z, a = rng.normal(0, 1, n), rng.normal(0, 1, n)
    o = np.clip(0.5 + 0.08 * z - 0.08 * a + rng.normal(0, 0.03, n), 0.1, 0.9)
    eq = pd.DataFrame([tenencia_desempleo(oi, y=1 + 0.03 * ai, **PARAMETROS_REGIONES) for oi, ai in zip(o, a)])
    ruido = rng.normal(0, 0.001, n)
    df = pd.DataFrame({"region": np.arange(n), "propiedad": o, "historia_titulacion": z,
                       "u_inquilinos": 100 * (eq.inquilinos + ruido), "u_propietarios": 100 * (eq.propietarios + ruido)})
    df["u_total"] = (1 - o) * df.u_inquilinos + o * df.u_propietarios
    alto, bajo = (tenencia_desempleo(v, **PARAMETROS_REGIONES) for v in (0.6, 0.4))
    centro = tenencia_desempleo(0.5, **PARAMETROS_REGIONES)
    return _marcar(df, efecto_macro=100 * (alto["total"] - bajo["total"]) / 0.2,
                   efecto_micro=100 * (centro["propietarios"] - centro["inquilinos"]))
