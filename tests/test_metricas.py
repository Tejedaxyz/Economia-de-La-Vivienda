"""Métricas anónimas del sitio (GoatCounter) y serie larga del tráfico del repositorio."""
from __future__ import annotations

import importlib.util
import re
import shutil
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]


def _modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


INY = _modulo("inyectar_analitica", RAIZ / "sitio/inyectar_analitica.py")
TRA = _modulo("trafico", RAIZ / ".github/scripts/trafico.py")
JS = (RAIZ / "sitio/medios/analitica.js").read_text(encoding="utf-8")


def test_modulo_sin_cookies_y_respeta_dnt():
    assert re.search(r"var CODIGO = '[a-z0-9-]*';", JS), "CODIGO debe ser un código de GoatCounter o vacío"
    assert "document.cookie" not in JS and "localStorage" not in JS
    assert "doNotTrack" in JS and "globalPrivacyControl" in JS
    assert "gc.zgo.at/count.js" in JS and "event: true" in JS


def test_inyector_rutas_relativas_e_idempotente(tmp_path):
    (tmp_path / "medios").mkdir()
    shutil.copy(RAIZ / "sitio/medios/analitica.js", tmp_path / "medios/analitica.js")
    paginas = {"index.html": "medios/analitica.js", "en/nivel.html": "../medios/analitica.js",
               "en/diapositivas/A1/A1.html": "../../../medios/analitica.js",
               "documentos/tareas/t1.html": "../../medios/analitica.js"}
    for p in paginas:
        (tmp_path / p).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / p).write_text("<html><head><title>x</title></head><body></body></html>", encoding="utf-8")
    (tmp_path / "diapositivas/_tema/mathjax").mkdir(parents=True)
    (tmp_path / "diapositivas/_tema/mathjax/x.html").write_text("<head></head>", encoding="utf-8")
    assert INY.main([str(tmp_path)]) == 0
    for p, rel in paginas.items():
        html = (tmp_path / p).read_text(encoding="utf-8")
        assert html.count(f'<script src="{rel}" defer></script>') == 1 and html.index(rel) < html.index("</head>")
    assert "analitica" not in (tmp_path / "diapositivas/_tema/mathjax/x.html").read_text(encoding="utf-8")
    antes = (tmp_path / "index.html").read_text(encoding="utf-8")
    INY.main([str(tmp_path)])
    assert (tmp_path / "index.html").read_text(encoding="utf-8") == antes


def test_pages_inyecta_despues_de_armar():
    wf = (RAIZ / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    assert "cp -r sitio/medios _site/medios" in wf
    assert wf.index("cp -r sitio/medios") < wf.index("python sitio/inyectar_analitica.py _site") < wf.index("upload-pages-artifact")


def test_eventos_agregados_sin_respuestas():
    for f in ("sitio/nivel.html", "en/nivel.html", "sitio/practica.html", "en/practica.html"):
        html = (RAIZ / f).read_text(encoding="utf-8")
        llamadas = re.findall(r"ev\(([^;]*?)\)(?:;|\})", html)
        assert llamadas, f
        for c in llamadas:   # solo nombres de sección, ids de reactivo, unidad, perfil, objetivo o nivel
            assert not re.search(r"\.t\b|\.q\b|disc|nota|textContent|value", c), (f, c)
    nivel = (RAIZ / "sitio/nivel.html").read_text(encoding="utf-8")
    for e in ("nivel/inicio", "nivel/fin/", "nivel/nose/", "nivel/fallo/", "nivel/avance/"):
        assert e in nivel


def test_fusion_de_trafico_omite_hoy_y_actualiza():
    previa = {"2026-12-01": (5, 2), "2026-12-02": (1, 1)}
    dias = [{"timestamp": "2026-12-02T00:00:00Z", "count": 7, "uniques": 3},
            {"timestamp": "2026-12-03T00:00:00Z", "count": 4, "uniques": 4},
            {"timestamp": "2026-12-04T00:00:00Z", "count": 9, "uniques": 9}]
    out = TRA.fusionar(previa, dias, "2026-12-04")
    assert out == {"2026-12-01": (5, 2), "2026-12-02": (7, 3), "2026-12-03": (4, 4)}
    assert list(out) == sorted(out)


def test_cortes_de_referentes(tmp_path):
    p = tmp_path / "r.csv"
    enc = ["corte", "referente", "visitas", "unicos"]
    TRA.agregar_corte(p, enc, "2026-12-07", [["google.com", 10, 4]])
    TRA.agregar_corte(p, enc, "2026-12-14", [["linkedin.com", 3, 2]])
    TRA.agregar_corte(p, enc, "2026-12-14", [["linkedin.com", 5, 3]])   # mismo corte: se reemplaza
    filas = p.read_text(encoding="utf-8").splitlines()
    assert filas == ["corte,referente,visitas,unicos", "2026-12-07,google.com,10,4", "2026-12-14,linkedin.com,5,3"]


def test_sin_token_no_hace_nada(monkeypatch, tmp_path):
    monkeypatch.delenv("TRAFICO_TOKEN", raising=False)
    monkeypatch.setattr(TRA, "DESTINO", tmp_path / "trafico")
    assert TRA.main() == 0 and not (tmp_path / "trafico").exists()


def test_flujo_semanal():
    wf = yaml.safe_load((RAIZ / ".github/workflows/trafico.yml").read_text(encoding="utf-8"))
    disp = wf.get("on", wf.get(True))
    assert "schedule" in disp and "workflow_dispatch" in disp
    assert wf["permissions"] == {"contents": "write"}
    texto = (RAIZ / ".github/workflows/trafico.yml").read_text(encoding="utf-8")
    assert "secrets.TRAFICO_TOKEN" in texto and "git add datos/trafico" in texto


def test_aviso_de_privacidad():
    assert "## Métricas y privacidad" in (RAIZ / "README.md").read_text(encoding="utf-8")
    assert "## Metrics and privacy" in (RAIZ / "README.en.md").read_text(encoding="utf-8")
    for f in ("sitio/index.html", "en/index.html"):
        html = (RAIZ / f).read_text(encoding="utf-8")
        assert "GoatCounter" in html and "https://vivienda.goatcounter.com/" in html, f


def test_contador_publico_en_portada():
    for f in ("sitio/index.html", "en/index.html"):
        html = (RAIZ / f).read_text(encoding="utf-8")
        assert 'id="contador" aria-live' in html and 'id="contador-n" hidden' in html and 'id="contador-t"' in html, f
        assert "vivienda.goatcounter.com/counter/TOTAL.json?start=2026-12-01" in html, f
        assert html.index('id="contador"') < html.index('id="programa"'), f   # en el encabezado


def test_resumen_en_audio_bilingue():
    for f, h in (("sitio/index.html", "Cómo saber si una casa está sobrevaluada"), ("en/index.html", "Testing home values with monthly rent")):
        html = (RAIZ / f).read_text(encoding="utf-8")
        assert 'id="audio"' in html and h in html, f
        assert 'href="https://notebooklm.link.google/J3PZYuk3oeri" target="_blank" rel="noopener"' in html, f
        assert 'href="https://notebooklm.link.google/FL38DI6ivVWH" target="_blank" rel="noopener"' in html, f
        assert 'medios/resumen-audio.m4a"' in html and 'medios/audio-overview-en.m4a"' in html, f
        assert html.count('<audio id="audiop') == 2 and 'data-for="audiop"' in html, f
        assert html.index('id="audio"') < html.index('id="programa"'), f
    assert "a.dataset.evento" in JS
    audio = RAIZ / "sitio/medios/resumen-audio.m4a"
    assert audio.exists() and audio.stat().st_size < 3_800_000
    en = RAIZ / "sitio/medios/audio-overview-en.m4a"
    assert en.exists() and en.stat().st_size < 3_800_000
