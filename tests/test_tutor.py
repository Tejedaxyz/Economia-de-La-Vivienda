"""El tutor socrático de Copilot: instrucciones, agente de solo lectura y entorno de Codespaces."""
import glob, json, re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _frontmatter(p):
    t = p.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    assert m, f"{p} sin frontmatter"
    return dict(re.findall(r'^([\w-]+):\s*(.+)$', m.group(1), re.M))


def test_instrucciones_del_repositorio():
    t = (RAIZ / ".github/copilot-instructions.md").read_text(encoding="utf-8")
    for clave in ("No entregas la solución completa", "Escalera de pistas", "Cita siempre tu fuente", "uc = i + τ + δ + γ − g"):
        assert clave in t
    for ruta in re.findall(r"`((?:labs|diapositivas|documentos|datos)/[^`*]+?)`", t):  # cada ruta citada existe
        assert (RAIZ / ruta.split()[0]).exists(), ruta


def test_instrucciones_por_ruta_apuntan_a_archivos_reales():
    archivos = sorted((RAIZ / ".github/instructions").glob("*.instructions.md"))
    assert len(archivos) == 2
    for p in archivos:
        fm = _frontmatter(p)
        assert fm.get("excludeAgent", "").strip('"') == "cloud-agent"
        for patron in fm["applyTo"].strip('"').split(","):
            assert glob.glob(str(RAIZ / patron), recursive=True), f"{p.name}: {patron} no cubre ningún archivo"


def test_agente_tutor_es_de_solo_lectura():
    fm = _frontmatter(RAIZ / ".github/agents/tutor.agent.md")
    herramientas = set(re.findall(r"'([^']+)'", fm["tools"]))
    assert herramientas and not herramientas & {"editFiles", "edit", "runCommands", "terminalLastCommand", "runInTerminal"}


def test_codespaces_instala_el_curso_y_copilot():
    dc = json.loads((RAIZ / ".devcontainer/devcontainer.json").read_text(encoding="utf-8"))
    assert "requirements.txt" in dc["postCreateCommand"] and "pip install -e ." in dc["postCreateCommand"]
    ext = dc["customizations"]["vscode"]["extensions"]
    assert "GitHub.copilot-chat" in ext and "ms-toolsai.jupyter" in ext
    for f in dc["customizations"]["codespaces"]["openFiles"]:
        assert (RAIZ / f).exists()


def test_guia_enlazada_en_ambos_idiomas():
    guia = (RAIZ / "TUTOR.md").read_text(encoding="utf-8")
    assert "# Course Socratic tutor (GitHub Copilot)" in guia and guia.count("| ") > 12
    for f in ("README.md", "README.en.md", "labs/README.md", "en/labs/README.md", "sitio/index.html", "en/index.html"):
        assert "TUTOR.md" in (RAIZ / f).read_text(encoding="utf-8"), f
