"""Pruebas de recuperación: cada estimador debe recuperar los parámetros del mundo simulado."""
import numpy as np
import pandas as pd
import pytest
import statsmodels.formula.api as smf

from vivienda import busqueda as Q, simulaciones as S, espacial as E, econometria as M


@pytest.fixture(scope="module")
def ciudad():
    return S.ciudad(n=900)


def test_sar_recupera_rho_y_gradiente(ciudad):
    c, v = ciudad, ciudad.attrs["verdad"]
    X = np.column_stack([np.ones(len(c)), np.log(c.m2), c.recamaras, c.antiguedad, c.dist_cbd,
                         np.minimum(c.dist_sub, 8), np.exp(-c.dist_parque / 2)])
    r = E.sar(c.log_precio, X, E.pesos_knn(c[["x", "y"]].to_numpy(), 8))
    assert r.rho == pytest.approx(v["rho"], abs=0.08)
    assert r.beta[4] == pytest.approx(v["gradiente_cbd"], abs=0.008)
    assert r.impactos["total"].iloc[4] == pytest.approx(r.beta[4] / (1 - r.rho), rel=1e-6)


def test_moran_detecta_autocorrelacion(ciudad):
    W = E.pesos_knn(ciudad[["x", "y"]].to_numpy(), 8)
    m = E.moran(ciudad.log_precio, W, permutaciones=99)
    assert m["I"] > 0.2 and m["p"] < 0.05
    ruido = np.random.default_rng(0).normal(size=len(ciudad))
    assert E.moran(ruido, W, permutaciones=99)["p"] > 0.01


def test_bloques_no_comparten_celdas(ciudad):
    xy = ciudad[["x", "y"]].to_numpy()
    f = E.bloques(xy, 3.0, k=5)
    celdas = pd.Series(list(map(tuple, np.floor(xy / 3.0).astype(int)))).astype(str)
    assert (pd.DataFrame({"c": celdas, "f": f}).groupby("c")["f"].nunique() == 1).all()


def test_lp_recupera_irf_promedio():
    est = []
    for sem in range(10, 16):
        mv = S.macro_vivienda(semilla=sem)
        est.append(M.proyecciones_locales(mv.log_precio_real, mv.sorpresa, H=18).loc[18, "beta"])
    verdad = S.macro_vivienda().attrs["verdad"]["irf_precio"][18]
    assert np.mean(est) == pytest.approx(verdad, abs=0.006)


def test_dml_recupera_efecto_lineal():
    from sklearn.ensemble import RandomForestRegressor

    rng = np.random.default_rng(3)
    n = 1500
    X = rng.normal(size=(n, 4))
    d = np.sin(X[:, 0]) + X[:, 1] ** 2 + rng.normal(size=n)
    y = 0.5 * d + np.cos(X[:, 0]) + X[:, 1] ** 2 + rng.normal(size=n)
    rf = RandomForestRegressor(n_estimators=100, min_samples_leaf=5, random_state=0)
    r = M.dml_plr(y, d, X, rf, rf, k=3)
    assert r["theta"] == pytest.approx(0.5, abs=3 * r["ee"] + 0.03)


def test_did_escalonado_sin_pretendencias_y_con_efecto():
    lt = S.linea_transporte()
    att = M.did_escalonado(lt, "log_ipv", "colonia", "anio", "cohorte")["att"]
    assert att.loc[att.index < -1].abs().max() < 0.02
    assert att.loc[att.index.isin([0, 1, 2])].min() > 0.02


def test_saiz_recupera_determinantes_de_elasticidad():
    m = S.municipios()
    d = m[(m.dlnP > 0.02) & (m.dlnQ > 0)]
    p = smf.ols("np.log(dlnQ/dlnP) ~ pendiente + agua + regulacion", d).fit().params
    assert p["pendiente"] == pytest.approx(-0.025, abs=0.006)
    assert p["regulacion"] == pytest.approx(-0.25, abs=0.06)


def test_rd_titulacion():
    t = S.titulacion()
    r = M.rd_local(-(t.anio_asentamiento - 2000), t.horas_fuera, 0)
    assert r["efecto"] == pytest.approx(7.0, abs=3 * r["ee"])


def test_impago_crece_con_ltv():
    h = S.hipotecas(n=8000)
    tasas = h.groupby(pd.cut(h.ltv0, [0.6, 0.8, 0.9, 1.0]), observed=True).impago.mean()
    assert tasas.is_monotonic_increasing


def test_simulaciones_marcadas():
    for df in [S.ciudad(n=200), S.municipios(50), S.titulacion(100), S.renta_corta(20),
               S.accesibilidad(10)[0], S.macro_vivienda(60), S.hipotecas(100), S.linea_transporte(20),
               S.busqueda_empleo(200), S.regiones_tenencia(20)]:
        assert df.attrs.get("sintetico") is True


def test_reserva_reproduce_cuadro_del_libro():
    """Cuadro 7.1 de las Lecciones: inquilino, propietario y propietario anclado."""
    esperado = {5: (1.44, 0.112, 0.152), 30: (1.19, 0.077, 0.207), 60: (1.18, 0.069, 0.224)}
    for K, (om, h, u) in esperado.items():
        s = Q.reserva(K)
        assert (round(s["omega"], 2), round(s["tasa_salida"], 3), round(s["desempleo"], 3)) == (om, h, u)
    a, b = Q.reserva(5), Q.reserva(30)
    assert b["acepta_cerca"] > a["acepta_cerca"] and b["acepta_lejos"] < a["acepta_lejos"]


def test_anclaje_y_precio_con_busqueda():
    assert Q.anclaje(0.04, 0.07, 25) == pytest.approx(0.254, abs=1e-3)
    assert Q.anclaje(0.09, 0.116, 20) == pytest.approx(0.161, abs=1e-3)
    assert Q.anclaje(0.08, 0.08, 20) == pytest.approx(0)
    m = Q.mercado_vivienda()
    assert m["precio"] == pytest.approx(10 + 0.7 * m["meses_venta"] / 12)   # costo de reposición + costo de vender
    with pytest.raises(ValueError):
        Q.mercado_vivienda(z=0.4)


def test_busqueda_recupera_salidas_y_reserva():
    d = S.busqueda_empleo()
    v, g = d.attrs["verdad"], d.groupby("propietario")
    h = g.encontro.sum() / g.meses.sum()                   # MV exponencial con censura
    ee = h / np.sqrt(g.encontro.sum())
    assert h[0] == pytest.approx(v["salida_inquilinos"], abs=3 * ee[0])
    assert h[1] == pytest.approx(v["salida_propietarios"], abs=3 * ee[1])
    K = np.where(d.propietario == 1, v["K_propietarios"], v["K_inquilinos"])
    neto = d.salario - np.minimum(v["t"] * d.distancia, v["r_mas_delta"] * K)
    omega = neto.groupby(d.propietario).min()
    assert omega[0] == pytest.approx(v["omega_inquilinos"], abs=0.01)
    assert omega[1] == pytest.approx(v["omega_propietarios"], abs=0.01)


def test_tenencia_micro_y_macro_tienen_signos_opuestos():
    mco, vi, micro = [], [], []
    for sem in range(20, 26):
        r = S.regiones_tenencia(semilla=sem)
        o, u, z = r.propiedad, r.u_total, r.historia_titulacion
        mco.append(np.cov(o, u)[0, 1] / o.var())
        vi.append(np.cov(z, u)[0, 1] / np.cov(z, o)[0, 1])
        micro.append((r.u_propietarios - r.u_inquilinos).mean())
    v = r.attrs["verdad"]
    assert v["efecto_micro"] < 0 < v["efecto_macro"]
    assert np.mean(micro) == pytest.approx(v["efecto_micro"], abs=0.02)
    assert np.mean(vi) == pytest.approx(v["efecto_macro"], abs=0.2)
    assert min(mco) > 1.5 * v["efecto_macro"]              # sesgo por productividad no observada
