"""Pruebas de la paquetería del curso. Corren sin conexión: pytest -q"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from vivienda import costo_uso, precio_fundamental, hamilton, hp, Ficha, lectores, datos, sinteticos
from vivienda.costo_uso import Supuestos, descomponer, brecha, g_implicita

MUESTRAS = Path(__file__).resolve().parents[1] / "datos" / "muestras"


# ---------------------------------------------------------------- costo de uso

def test_costo_uso_suma_componentes():
    assert costo_uso(0.116, 0.001, 0.025, 0.02, 0.07) == pytest.approx(0.092)


def test_precio_fundamental_y_brecha_consistentes():
    s = Supuestos()
    uc = costo_uso(s.i, s.tau, s.delta, s.gamma, s.g)
    pf = precio_fundamental(10_000, uc)
    assert pf == pytest.approx(120_000 / 0.092)
    assert brecha(pf, 10_000, s) == pytest.approx(0.0, abs=1e-9)


def test_precio_no_acotado_si_uc_no_positivo():
    assert np.isnan(precio_fundamental(10_000, costo_uso(0.05, 0, 0.01, 0, 0.08)))


def test_g_implicita_invierte_la_brecha():
    s = Supuestos()
    g = g_implicita(2_000_000, 10_000, s)
    s2 = Supuestos(g=g)
    assert brecha(2_000_000, 10_000, s2) == pytest.approx(0.0, abs=1e-9)


def test_descomposicion_suma_uc():
    s = Supuestos()
    assert sum(descomponer(s).values()) == pytest.approx(100 * costo_uso(s.i, s.tau, s.delta, s.gamma, s.g))


def test_deduccion_de_intereses_reduce_uc():
    con = costo_uso(0.116, 0, 0.02, 0.02, 0.05, t_ingreso=0.3, deduce_intereses=True)
    sin = costo_uso(0.116, 0, 0.02, 0.02, 0.05)
    assert con < sin


# ---------------------------------------------------------------- filtros

def _ar_trim(n=200, semilla=1):
    rng = np.random.default_rng(semilla)
    idx = pd.date_range("1975-01-01", periods=n, freq="QS")
    return pd.Series(np.cumsum(0.005 + rng.normal(0, 0.01, n)), index=idx)


def test_hamilton_paseo_aleatorio_ciclo_es_suma_de_choques():
    # Para un paseo aleatorio con deriva, Hamilton (2018) muestra que el ciclo es y_{t+h} - y_t
    # menos su media. Los rezagos son casi colineales, así que se prueba la suma de pendientes (~1)
    # y que el ciclo se parezca a y_{t+h} - y_t centrado.
    y = _ar_trim(400)
    r = hamilton(y, h=8, p=4)
    b = r.attrs["coeficientes"]
    assert sum(b[1:]) == pytest.approx(1.0, abs=0.05)
    dif = (y.shift(-8) - y).shift(8)
    c = pd.concat([r["ciclo"], dif - dif.mean()], axis=1).dropna()
    assert c.corr().iloc[0, 1] > 0.9


def test_hamilton_pierde_h_mas_p_menos_1_obs():
    y = _ar_trim(120)
    r = hamilton(y)
    assert r["ciclo"].isna().sum() == 8 + 4 - 1
    assert r.index.equals(y.index)


def test_hp_ciclo_media_cero():
    y = _ar_trim(120)
    assert abs(hp(y)["ciclo"].mean()) < 1e-6


def test_hamilton_rechaza_series_cortas():
    with pytest.raises(ValueError):
        hamilton(_ar_trim(15))


# ---------------------------------------------------------------- ficha

def test_ficha_detecta_faltantes_y_hash():
    f = Ficha(serie="x", publicador="", anada="2026", unidad="índice", geografia="MX",
              frecuencia="trimestral", transformacion="log", licencia="Libre Uso MX")
    p = f.validar()
    assert "falta publicador" in p and any("sha256" in x for x in p)


def test_ficha_sintetica_lleva_aviso():
    f = Ficha(serie="x", publicador="y", anada="s", unidad="u", geografia="g", frecuencia="f",
              transformacion="t", licencia="l", sintetico=True)
    assert f.validar() == [] and "SINTÉTICOS" in f.como_markdown()


# ---------------------------------------------------------------- lectores

def test_lector_banxico():
    s = lectores.banxico_sie((MUESTRAS / "banxico_sie.json").read_text(encoding="utf-8"), "SF61745")
    assert len(s) == 4 and s.isna().sum() == 1 and s.iloc[-1] == 6.75


def test_lector_inegi_trimestral():
    s = lectores.inegi_bie((MUESTRAS / "inegi_bie.json").read_text(encoding="utf-8"))
    assert s.index[0] == pd.Timestamp("2025-07-01") and s.isna().sum() == 1


def test_lector_bcb():
    s = lectores.bcb_sgs((MUESTRAS / "bcb_sgs.json").read_text(encoding="utf-8"))
    assert s.iloc[2] == pytest.approx(0.51)


def test_lector_bis():
    s = lectores.bis_sdmx_csv((MUESTRAS / "bis_sdmx.csv").read_text(encoding="utf-8"))
    assert s.index[1] == pd.Timestamp("2025-10-01") and np.isnan(s.iloc[2])


def test_lector_bcrp():
    s = lectores.bcrp((MUESTRAS / "bcrp.json").read_text(encoding="utf-8"))
    assert s.index[0] == pd.Timestamp("2025-07-01") and s.iloc[1] == 4150 and np.isnan(s.iloc[2])
    m = lectores.bcrp({"periods": [{"name": "Ene.2026", "values": ["1"]}, {"name": "Set.2026", "values": ["2"]}]})
    assert m.index[-1] == pd.Timestamp("2026-09-01")


def test_hechos_empiricos():
    h = datos.hechos()
    assert h["id"].is_unique and h[["valor", "publicador", "anada", "unidad_curso"]].notna().all().all()
    assert set(h["unidad_curso"]) <= {"A1", "A2", "A3", "A4", "A5", "A6", "B1", "B2", "B3", "B4", "B5", "B6"}
    d = datos.hechos("deficit_latam")
    assert len(d) == 16 and d.loc[~d["consistente"], "pais"].tolist() == ["Honduras"]


def test_tipos_del_catalogo():
    tipos = {"banxico_sie", "inegi_bie", "bcb_sgs", "bis_sdmx", "bcrp", "url_csv", "url_xlsx", "manual"}
    for fid, f in datos.fuentes().items():
        assert f["tipo"] in tipos, fid
        if f.get("verificado"):
            assert f.get("serie") or f.get("clave") or f.get("url"), f"{fid} verificado sin identificador"


def test_lector_tabla_trimestres():
    df = pd.DataFrame({"periodo": ["2025T3", "2025T4", "2026T1"], "v": ["1", "2", "3"]})
    s = lectores.tabla(df, "periodo", "v")
    assert s.index[-1] == pd.Timestamp("2026-01-01")


# ---------------------------------------------------------------- datos

def test_sinteticos_deterministas():
    a, b = sinteticos.generar(), sinteticos.generar()
    assert all(a[k].equals(b[k]) for k in a)


def test_catalogo_completo():
    cat = datos.fuentes()
    for fid, f in cat.items():
        for campo in ("nombre", "publicador", "tipo", "licencia", "frecuencia", "unidad"):
            assert f.get(campo), f"{fid} sin {campo}"
    assert set(sinteticos.generar()) <= set(cat)


def test_congelado_y_verificacion(tmp_path, monkeypatch):
    raiz = tmp_path / "r"
    (raiz / "datos").mkdir(parents=True)
    (raiz / "datos" / "fuentes.yaml").write_text(
        (Path(datos.rutas()["fuentes"])).read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setenv("VIVIENDA_RAIZ", str(raiz))
    fake = pd.Series([1.0, 2.0, 3.0], index=pd.date_range("2026-01-01", periods=3, freq="MS"))
    monkeypatch.setattr(datos, "descargar", lambda fid, **k: (fake.rename(fid), "https://ejemplo"))
    e = datos.congelar("banxico_tasa_objetivo")
    assert e["filas"] == 3 and len(e["sha256"]) == 64
    assert datos.verificar()["ok"].all()
    s, f = datos.cargar("banxico_tasa_objetivo")
    assert not f.sintetico and f.validar() == [] and s.iloc[-1] == 3.0
    (raiz / "datos" / "congelados" / "banxico_tasa_objetivo.csv").write_text("fecha,valor\n2026-01-01,9\n")
    assert not datos.verificar()["ok"].all()
    with pytest.raises(ValueError):
        datos.cargar("banxico_tasa_objetivo")


def test_no_verificado_requiere_forzar(tmp_path, monkeypatch):
    with pytest.raises(PermissionError):
        datos.congelar("banxico_tasa_hipotecaria")
