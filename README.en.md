# Housing Economics: Mexico and Latin America

[Español](README.md) · **English**

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Tejedaxyz/Economia-de-La-Vivienda?quickstart=1) · **Socratic tutor with GitHub Copilot:** see [TUTOR.md](TUTOR.md#course-socratic-tutor-github-copilot)

Open, reproducible materials for the course *Housing Economics: Mexico and Latin America* (*Economía de la Vivienda*; Dr. Leonardo González Tejeda, spring 2027 edition): Quarto slides, Jupyter labs, the `vivienda` package and the infrastructure to freeze official data. The course is bilingual: the English version lives in `en/` with the same structure as the Spanish one.

Published site: https://tejedaxyz.github.io/Economia-de-La-Vivienda/en/ · Spanish: https://tejedaxyz.github.io/Economia-de-La-Vivienda/

| Content | License |
|---|---|
| Slides, notes, assignments and site (`diapositivas/`, `sitio/`, `en/`, lab text) | [CC BY 4.0](LICENSE-CONTENIDO.md) |
| Code (`src/`, `tests/`, `figuras_curso.py`, lab code cells) | [MIT](LICENSE) |
| Data (`datos/congelados/`) | Each publisher's; see [FUENTES.md](FUENTES.md) |

## Structure

```
Economia-de-La-Vivienda/
├── src/vivienda/          package: data, filters, user cost, measurement sheets, spatial,
│                          econometrics (LP, DML, DiD, RD) and simulated worlds
├── datos/                 source catalog (fuentes.yaml), frozen snapshots with sha256,
│                          SYNTHETIC test data, API response samples
├── labs/ · en/labs/       12 labs (Spanish · English): lab00 (user cost), A1, A3–A6, B1–B6
├── diapositivas/ · en/diapositivas/   Quarto reveal.js: the 12 units (A1–A6, B1–B6)
├── documentos/ · en/documentos/       mathematical appendix and Assignments 1–5
├── sitio/index.html · en/index.html   public course page
├── sitio/hechos.html · en/hechos.html empirical fact sheet (data in datos/hechos/)
├── evaluacion/ → sitio/practica.html · en/practica.html   practice bank for A1–A3 and Canvas export
├── libro/                 Lectures in Housing and Labor Economics (LaTeX, Spanish and English)
├── tests/                 pytest (includes bilingual parity checks)
├── figuras/               output of figuras_curso.py: Spanish in figuras/, English in figuras/en/
└── figuras_curso.py       regenerates every figure offline, in both languages
```

Function, variable and measurement-sheet field names stay in Spanish in both versions, because they are the `vivienda` package's API (for example, `costo_uso` = user cost, `ficha` = measurement sheet, `cargar` = load, `congelar` = freeze).

## Reproduce it on your computer

```bash
git clone --filter=blob:none https://github.com/Tejedaxyz/Economia-de-La-Vivienda.git
cd Economia-de-La-Vivienda
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
python figuras_curso.py --verificar-datos             # offline; --idioma en for English only
pytest -q
```

Slides and documents (requires [Quarto](https://quarto.org) ≥ 1.5):

```bash
python diapositivas/_tema/preparar.py                 # once: local MathJax and fonts
quarto render en/diapositivas                         # the 12 English decks
quarto render en/documentos                           # appendix and assignments in English
```

## Data: freeze, verify, never depend on the network on exam day

1. Copy `.env.example` to `.env` and add your tokens (Banxico SIE and INEGI are free, with registration).
2. Review the entries in `datos/fuentes.yaml` marked `verificado: false`: identifiers or URLs that must be confirmed in the publisher's catalog before freezing.
3. Freeze and verify:

```bash
python -m vivienda congelar --fuente todas          # download, save CSV and record sha256
python -m vivienda verificar                        # recompute hashes against the manifest
python -m vivienda estado                           # which series are real and which synthetic
```

If a real snapshot is missing, the labs fall back to the synthetic version in `datos/prueba/` and **every figure says so in its title**. No course conclusion is ever written with synthetic data.

Document-based figures (surveys, bulletins, reports) live in `datos/hechos/` with their measurement sheet and feed the site's [empirical fact sheet](https://tejedaxyz.github.io/Economia-de-La-Vivienda/en/hechos.html) (`sitio/hechos.html`, `en/hechos.html`).

**Practice and formative assessment.** `evaluacion/` holds a bilingual bank of 46 practice items for A1–A3, tied to learning objectives (`objetivos.yaml`) and to a catalog of misconceptions (`errores.yaml`): every distractor embodies one misconception, and the feedback points to the slide where the idea lives. `python evaluacion/construir.py` validates the bank and builds the [practice page](https://tejedaxyz.github.io/Economia-de-La-Vivienda/en/practica.html); with `--qti folder/` it writes QTI packages for Canvas. The **concept inventory** (24 items, before and after the course) is not published in the repository, so as not to invalidate the measurement; instructors can request it from the author. `evaluacion/analizar_inventario.py` computes Hake's normalized gain, gains by objective and the frequency of each misconception before and after. The **placement test** (["Where do I start?"](https://tejedaxyz.github.io/Economia-de-La-Vivienda/en/nivel.html)) is 20 items linked by one case, from basic to very advanced (`evaluacion/posicionamiento.yaml`); it discusses every solution, connects each idea to other fields and ends in a dashboard with entry level, strengths by dimension, a unit map and a study route by profile, goal and available hours. Labs 0, A1 and A3 include "Check your understanding" cells (`vivienda.autoevaluacion.comprobar`) that say whether a hand-computed answer is right and, if not, give a hint without revealing the value.

## Labs: the simulated world first

Every lab from A3 to B6 starts in a simulated world (`vivienda.simulaciones`) with known true parameters and checks that the estimator recovers them; `tests/test_modelos.py` verifies this on every change. Then it is repeated with frozen real data. No number from a simulated world describes Mexico or the region. Continuous integration runs all 24 notebooks (Spanish and English) from top to bottom on Linux, Windows and macOS.

## Pulse of the field

["Pulse of the field"](https://tejedaxyz.github.io/Economia-de-La-Vivienda/en/pulso.html) shows with open data how relevant the course's approach is outside the classroom: research output by year, region and method (OpenAlex), official house price indices and their reported methods (BIS), and search interest (a Google Trends snapshot, with its measurement changes flagged). The Pages workflow refreshes it every Monday with `datos/pulso/actualizar.py`; `sitio/construir_pulso.py` builds the Spanish and English pages, and every chart carries its measurement sheet.

## Narrative graph

["Narrative graph"](https://tejedaxyz.github.io/Economia-de-La-Vivienda/en/grafo.html) shows where the global housing conversation is heading and who moves it: a map of 19 narratives by size and momentum, Latin America's presence in each, the co-authorship network among the most active institutions (with its bridges) and the frames central banks use to talk about housing (BIS speeches). It separates prediction, judgment and action, ending in regional gaps and advantages tied to the course units. Data: `datos/grafo/actualizar.py` (OpenAlex and BIS, refreshed every Monday); page: `sitio/construir_grafo.py`.

## Metrics and privacy

The site counts its use anonymously with [GoatCounter](https://www.goatcounter.com) (open source, no cookies). The `sitio/medios/analitica.js` module is inserted at publish time into every page (home, fact sheet, practice, placement test, slides, annex and assignments) in both languages, and is switched on by setting the account code in `CODIGO`; empty, it sends nothing. It records page views by country, device and referrer; placement-test starts, progress, declared profile and goal, entry level and items missed or answered "I don't know yet"; practice rounds and missed items; book downloads and exits to labs and Codespaces. It does not record names, emails, full answers or identifiers, and it honors "Do Not Track" and Global Privacy Control. The statistics are public at [vivienda.goatcounter.com](https://vivienda.goatcounter.com/) (updated hourly). Repository traffic is saved weekly in `datos/trafico/` by the `trafico` workflow (GitHub keeps only 14 days); it needs a `TRAFICO_TOKEN` secret, a fine-grained token scoped to this repository with *Administration: Read-only*.

## AI use

Every submission includes a brief first-person statement of what was asked of an AI assistant and what was checked by hand. See the course site.

## Cite

See [CITATION.cff](CITATION.cff). Cite the tagged version you used.

## Credits

The structure (three questions, blocks A/B, offline replication, CC BY 4.0 + MIT) follows Jorge Alonso-Ortiz's Advanced Macroeconomics course (ITAM). The course info, published solutions, instructor notes and downloadable package follow MIT OpenCourseWare practices. Neither institution endorses this course. The course does not incorporate OCW material (CC BY-NC-SA 4.0) into its slides; it only links to it.
