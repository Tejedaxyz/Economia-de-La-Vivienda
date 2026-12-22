"""Lectores (parsers) de las respuestas de cada API. Funciones puras: texto/JSON -> Series.

Se prueban contra respuestas de ejemplo en `datos/muestras/`. Si un publicador cambia su
formato, falla la prueba del lector, no el laboratorio el día del examen.
"""
from __future__ import annotations

import io
import json

import numpy as np
import pandas as pd

NO_DATO = {"N/E", "NE", "", "N/D", "ND", "-", "..", "NaN", "nan"}


def _num(x):
    if x is None:
        return np.nan
    s = str(x).strip().replace(",", "")
    return np.nan if s in NO_DATO else float(s)


def banxico_sie(payload: str | dict, serie: str | None = None) -> pd.Series:
    """Respuesta de /SieAPIRest/service/v1/series/{id}/datos/{ini}/{fin}.

    Formato: {"bmx": {"series": [{"idSerie": ..., "datos": [{"fecha": "dd/mm/aaaa", "dato": "x"}]}]}}
    """
    d = json.loads(payload) if isinstance(payload, str) else payload
    series = d["bmx"]["series"]
    s = next((x for x in series if serie is None or x.get("idSerie") == serie), None)
    if s is None:
        raise KeyError(f"serie {serie} no está en la respuesta")
    datos = s.get("datos") or []
    idx = pd.to_datetime([x["fecha"] for x in datos], format="%d/%m/%Y")
    out = pd.Series([_num(x["dato"]) for x in datos], index=idx, name=s.get("idSerie"))
    return out.sort_index()


def inegi_bie(payload: str | dict) -> pd.Series:
    """Respuesta de la API de indicadores del INEGI (BIE/BISE), formato JSON.

    Formato: {"Series": [{"INDICADOR": id, "FREQ": f, "OBSERVATIONS": [{"TIME_PERIOD": "2024/03",
    "OBS_VALUE": "x"}]}]}. TIME_PERIOD: "aaaa/mm" mensual, "aaaa/0t" trimestral, "aaaa" anual.
    """
    d = json.loads(payload) if isinstance(payload, str) else payload
    s = d["Series"][0]
    obs = s["OBSERVATIONS"]
    per = [o["TIME_PERIOD"] for o in obs]
    trimestral = all(len(p) == 7 and p[5:7] in ("01", "02", "03", "04") for p in per) and \
        str(s.get("FREQ", "")).strip() in ("9", "trimestral", "Q")
    if trimestral:
        idx = pd.PeriodIndex([f"{p[:4]}Q{int(p[5:])}" for p in per], freq="Q").to_timestamp()
    elif all(len(p) == 4 for p in per):
        idx = pd.to_datetime(per, format="%Y")
    else:
        idx = pd.to_datetime(per, format="%Y/%m")
    out = pd.Series([_num(o["OBS_VALUE"]) for o in obs], index=idx, name=s.get("INDICADOR"))
    return out.sort_index()


def bcb_sgs(payload: str | list) -> pd.Series:
    """Respuesta de api.bcb.gov.br/dados/serie/bcdata.sgs.{n}/dados?formato=json.

    Formato: [{"data": "dd/mm/aaaa", "valor": "x"}]
    """
    d = json.loads(payload) if isinstance(payload, str) else payload
    idx = pd.to_datetime([x["data"] for x in d], format="%d/%m/%Y")
    return pd.Series([_num(x["valor"]) for x in d], index=idx).sort_index()


def bis_sdmx_csv(texto: str) -> pd.Series:
    """CSV SDMX del portal de datos del BIS: columnas TIME_PERIOD y OBS_VALUE."""
    df = pd.read_csv(io.StringIO(texto))
    per = df["TIME_PERIOD"].astype(str)
    if per.str.contains("-Q").all():
        idx = pd.PeriodIndex(per.str.replace("-", ""), freq="Q").to_timestamp()
    else:
        idx = pd.to_datetime(per)
    return pd.Series(df["OBS_VALUE"].map(_num).to_numpy(), index=idx).sort_index()


_MESES = {"Ene": 1, "Feb": 2, "Mar": 3, "Abr": 4, "May": 5, "Jun": 6, "Jul": 7, "Ago": 8,
          "Sep": 9, "Set": 9, "Oct": 10, "Nov": 11, "Dic": 12}


def bcrp(payload: str | dict) -> pd.Series:
    """Respuesta de estadisticas.bcrp.gob.pe/estadisticas/series/api/{codigo}/json/{ini}/{fin}.

    Formato: {"config": {...}, "periods": [{"name": "T1.13", "values": ["4324"]}]}.
    name: "T{t}.{aa}" trimestral, "Ene.2013" mensual, "2013" anual. Faltantes: "n.d.".
    """
    d = json.loads(payload) if isinstance(payload, str) else payload
    per = [p["name"] for p in d["periods"]]
    val = [_num(None if str(p["values"][0]).strip().lower() == "n.d." else p["values"][0])
           for p in d["periods"]]
    idx = []
    for n in per:
        n = n.strip()
        if n[0] == "T" and "." in n:                      # T3.25
            t, a = n[1:].split(".")
            a = int(a) + (2000 if len(a) == 2 else 0)
            idx.append(pd.Period(f"{a}Q{int(t)}", freq="Q").to_timestamp())
        elif "." in n:                                    # Ene.2013
            m, a = n.split(".")
            idx.append(pd.Timestamp(int(a), _MESES[m[:3].title()], 1))
        else:                                             # 2013
            idx.append(pd.Timestamp(int(n), 1, 1))
    return pd.Series(val, index=pd.DatetimeIndex(idx)).sort_index()


def tabla(df: pd.DataFrame, col_fecha: str, col_valor: str) -> pd.Series:
    """CSV/XLSX genérico ya leído: toma dos columnas y devuelve una Series ordenada."""
    f = df[col_fecha].astype(str).str.strip()
    if f.str.match(r"^\d{4}[- /]?[Qq]?T?[1-4]$").all():
        f = f.str.extract(r"(\d{4})\D*([1-4])$").apply(lambda r: f"{r[0]}Q{r[1]}", axis=1)
        idx = pd.PeriodIndex(f, freq="Q").to_timestamp()
    else:
        idx = pd.to_datetime(f, dayfirst=True)
    return pd.Series(df[col_valor].map(_num).to_numpy(), index=idx).sort_index()
