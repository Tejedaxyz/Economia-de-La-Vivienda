"""Catálogo, descarga, congelado y carga de datos.

Flujo:
    congelar(id)  descarga con la API del publicador -> datos/congelados/{id}.csv
                  y registra sha256, fecha, URL (sin token), licencia en manifiesto.json
    verificar()   recalcula sha256 de cada instantánea contra el manifiesto (sin conexión)
    cargar(id)    devuelve (Series, Ficha): la instantánea real si existe; si no, la sintética
    estado()      tabla de qué series son reales, sintéticas o faltan

Los tokens se leen de variables de entorno (BANXICO_TOKEN, INEGI_TOKEN) o de `.env`;
nunca se escriben en el manifiesto ni en el repositorio.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import os
import warnings
from pathlib import Path

import pandas as pd

from . import lectores
from .ficha import Ficha


# ---------------------------------------------------------------- rutas

def raiz() -> Path:
    if os.environ.get("VIVIENDA_RAIZ"):
        return Path(os.environ["VIVIENDA_RAIZ"]).resolve()
    for base in [Path.cwd(), *Path.cwd().parents, Path(__file__).resolve().parents[2]]:
        if (base / "datos" / "fuentes.yaml").exists():
            return base
    raise FileNotFoundError("No encuentro datos/fuentes.yaml; define VIVIENDA_RAIZ")


def rutas() -> dict[str, Path]:
    r = raiz() / "datos"
    return {"fuentes": r / "fuentes.yaml", "congelados": r / "congelados",
            "prueba": r / "prueba", "muestras": r / "muestras",
            "manifiesto": r / "congelados" / "manifiesto.json"}


def fuentes() -> dict:
    import yaml

    with open(rutas()["fuentes"], encoding="utf-8") as f:
        return yaml.safe_load(f)


def _token(nombre: str) -> str:
    if os.environ.get(nombre):
        return os.environ[nombre]
    env = raiz() / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8").splitlines():
            if linea.strip().startswith(nombre + "="):
                return linea.split("=", 1)[1].strip()
    raise RuntimeError(f"Falta {nombre}: ponlo en .env o como variable de entorno")


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 16), b""):
            h.update(bloque)
    return h.hexdigest()


def _manifiesto() -> dict:
    m = rutas()["manifiesto"]
    return json.loads(m.read_text(encoding="utf-8")) if m.exists() else {}


def _guardar_manifiesto(m: dict) -> None:
    p = rutas()["manifiesto"]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(m, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- descarga

def _get(url: str, headers: dict | None = None, timeout: int = 60) -> bytes:
    import requests

    r = requests.get(url, headers=headers or {}, timeout=timeout)
    r.raise_for_status()
    return r.content


def descargar(fid: str, inicio: str = "2000-01-01", fin: str | None = None) -> tuple[pd.Series, str]:
    """Descarga una fuente del catálogo. Devuelve (serie, url_sin_token)."""
    f = fuentes()[fid]
    fin = fin or dt.date.today().isoformat()
    tipo = f["tipo"]
    if tipo == "banxico_sie":
        if not f.get("serie"):
            raise ValueError(f"{fid}: falta el identificador de serie en fuentes.yaml")
        url = (f"https://www.banxico.org.mx/SieAPIRest/service/v1/series/{f['serie']}"
               f"/datos/{inicio}/{fin}")
        s = lectores.banxico_sie(_get(url, {"Bmx-Token": _token("BANXICO_TOKEN")}).decode(), f["serie"])
    elif tipo == "inegi_bie":
        if not f.get("serie"):
            raise ValueError(f"{fid}: falta el identificador del indicador en fuentes.yaml")
        base = ("https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/INDICATOR/"
                f"{f['serie']}/es/{f.get('area', '0700')}/false/{f.get('banco', 'BIE')}/2.0/")
        s = lectores.inegi_bie(_get(base + _token("INEGI_TOKEN") + "?type=json").decode())
        url = base + "TOKEN?type=json"
    elif tipo == "bcb_sgs":
        d0 = pd.Timestamp(inicio).strftime("%d/%m/%Y")
        d1 = pd.Timestamp(fin).strftime("%d/%m/%Y")
        url = (f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{f['serie']}/dados"
               f"?formato=json&dataInicial={d0}&dataFinal={d1}")
        s = lectores.bcb_sgs(_get(url).decode())
    elif tipo == "bis_sdmx":
        url = f"https://stats.bis.org/api/v1/data/{f['flujo']}/{f['clave']}/all?format=csv"
        s = lectores.bis_sdmx_csv(_get(url).decode())
    elif tipo == "bcrp":
        a0, a1 = pd.Timestamp(inicio), pd.Timestamp(fin)
        if f.get("frecuencia") == "trimestral":
            p0, p1 = f"{a0.year}-{a0.quarter}", f"{a1.year}-{a1.quarter}"
        elif f.get("frecuencia") == "mensual":
            p0, p1 = f"{a0.year}-{a0.month}", f"{a1.year}-{a1.month}"
        else:
            p0, p1 = str(a0.year), str(a1.year)
        url = (f"https://estadisticas.bcrp.gob.pe/estadisticas/series/api/{f['serie']}"
               f"/json/{p0}/{p1}")
        s = lectores.bcrp(_get(url).decode("utf-8", errors="replace"))
    elif tipo in ("url_csv", "url_xlsx"):
        if not f.get("url"):
            raise ValueError(f"{fid}: falta la URL en fuentes.yaml")
        url = f["url"]
        crudo = _get(url)
        df = (pd.read_csv(io.BytesIO(crudo)) if tipo == "url_csv"
              else pd.read_excel(io.BytesIO(crudo), sheet_name=f.get("hoja") or 0))
        s = lectores.tabla(df, f["columnas"]["fecha"], f["columnas"]["valor"])
    elif tipo == "manual":
        crudo = rutas()["congelados"] / fid / "crudo.xlsx"
        if not crudo.exists():
            raise FileNotFoundError(f"{fid}: {f.get('instrucciones', 'descarga manual requerida')}")
        url = f"manual:{crudo.name}"
        df = pd.read_excel(crudo)
        s = lectores.tabla(df, f["columnas"]["fecha"], f["columnas"]["valor"])
    else:
        raise ValueError(f"tipo desconocido: {tipo}")
    agg = f.get("agregar_a")
    if agg == "mensual":
        s = s.resample("MS").mean()
    elif agg == "trimestral":
        s = s.resample("QS").mean()
    return s.dropna().rename(fid), url


def congelar(fid: str, forzar: bool = False, **kw) -> dict:
    """Descarga, guarda CSV y registra la entrada del manifiesto."""
    f = fuentes()[fid]
    if not f.get("verificado") and not forzar:
        raise PermissionError(f"{fid} tiene verificado: false. Confirma el identificador "
                              "en el catálogo del publicador o usa --forzar.")
    s, url = descargar(fid, **kw)
    destino = rutas()["congelados"] / f"{fid}.csv"
    destino.parent.mkdir(parents=True, exist_ok=True)
    s.index.name = "fecha"
    s.to_frame("valor").to_csv(destino)
    m = _manifiesto()
    m[fid] = {"archivo": destino.name, "sha256": sha256(destino), "url": url,
              "descargado": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
              "primera": str(s.index.min().date()), "ultima": str(s.index.max().date()),
              "filas": int(len(s)), "publicador": f["publicador"], "licencia": f["licencia"]}
    _guardar_manifiesto(m)
    return m[fid]


def verificar() -> pd.DataFrame:
    """Recalcula sha256 de cada instantánea. Columna `ok` falsa si algo cambió o falta."""
    filas = []
    for fid, e in _manifiesto().items():
        p = rutas()["congelados"] / e["archivo"]
        actual = sha256(p) if p.exists() else ""
        filas.append({"fuente": fid, "ok": actual == e["sha256"], "existe": p.exists(),
                      "ultima": e.get("ultima"), "descargado": e.get("descargado")})
    return pd.DataFrame(filas, columns=["fuente", "ok", "existe", "ultima", "descargado"])


# ---------------------------------------------------------------- carga

def _leer_csv(p: Path) -> pd.Series:
    df = pd.read_csv(p, parse_dates=["fecha"]).set_index("fecha")
    return df["valor"].rename(p.stem)


def cargar(fid: str, permitir_sintetico: bool = True) -> tuple[pd.Series, Ficha]:
    """(serie, ficha). Usa la instantánea real si existe y su hash coincide."""
    cat = fuentes()[fid]
    m = _manifiesto().get(fid)
    real = rutas()["congelados"] / f"{fid}.csv"
    base = cat.get("ficha", {})
    comun = dict(serie=cat["nombre"], publicador=cat["publicador"], unidad=cat["unidad"],
                 geografia=cat.get("pais", ""), frecuencia=cat["frecuencia"],
                 transformacion="nivel, sin transformar", licencia=cat["licencia"],
                 cobertura=base.get("cobertura", ""), metodo=base.get("metodo", ""),
                 sesgos=base.get("sesgos", ""))
    if m and real.exists():
        if sha256(real) != m["sha256"]:
            raise ValueError(f"{fid}: el sha256 no coincide con el manifiesto. "
                             "Vuelve a congelar o restaura el archivo.")
        return _leer_csv(real), Ficha(anada=f"{m['ultima']} (descarga {m['descargado']})",
                                      sha256=m["sha256"], **comun)
    if not permitir_sintetico:
        raise FileNotFoundError(f"{fid}: no hay instantánea real congelada")
    p = rutas()["prueba"] / f"{fid}.csv"
    if not p.exists():
        from .sinteticos import escribir

        escribir(rutas()["prueba"])
    warnings.warn(f"{fid}: usando DATOS SINTÉTICOS de práctica", stacklevel=2)
    comun["serie"] = comun["serie"] + " [SINTÉTICO]"
    return _leer_csv(p), Ficha(anada="sintético, semilla fija", sintetico=True, **comun)


def estado() -> pd.DataFrame:
    m = _manifiesto()
    filas = []
    for fid, f in fuentes().items():
        real = fid in m and (rutas()["congelados"] / f"{fid}.csv").exists()
        filas.append({"fuente": fid, "pais": f.get("pais"), "datos": "real" if real else "sintético",
                      "verificado": bool(f.get("verificado")), "licencia": f["licencia"]})
    return pd.DataFrame(filas)


def hechos(tabla: str = "hechos_empiricos") -> pd.DataFrame:
    """Tablas de hechos empíricos tomados de documentos (encuestas, boletines, informes).

    No vienen de una API: cada fila trae su ficha de medición (publicador, añada, unidad,
    cobertura, sesgos) y la URL del documento. Tablas: "hechos_empiricos", "deficit_latam".
    Son el respaldo del fact sheet del curso (sitio/hechos.html).
    """
    ruta = raiz() / "datos" / "hechos" / f"{tabla}.csv"
    return pd.read_csv(ruta, comment="#")

