# Labs (English)

Stuck? Open the course in Codespaces and ask the Copilot **Socratic tutor**: hints, not answers. Setup in [TUTOR.md](../../TUTOR.md#course-socratic-tutor-github-copilot).

Spanish originals: [`../../labs/`](../../labs/). Code, variable names and data columns are identical in both versions; only text, comments and figure labels are translated.

| Notebook | Unit | Question | Basis for |
|---|---|---|---|
| `lab00_costo_uso.ipynb` | A2 (session 1) | Is a home that rents for $10,000 and costs $2,000,000 expensive? | Assignment 1-A |
| `labA1_indices.ipynb` | A1 | Do house prices in Mexico, Colombia and Brazil move together? | Assignment 1-B |
| `labA3_gradiente.ipynb` | A3 | How much does price fall per km away from the center? | Assignment 2 |
| `labA4_oferta.ipynb` | A4 | Why does the same shock raise prices in one place and quantities in another? | — |
| `labA5_avm.ipynb` | A5 | How well does a machine value homes, and how is its error measured? | Assignment 3 |
| `labA6_espacial.ipynb` | A6 | What is a new station worth? Impacts and staggered DiD | Project |
| `labB1_hipotecas.ipynb` | B1 | Why do households stop paying a mortgage? | — |
| `labB2_proyecciones.ipynb` | B2 | How do house prices respond to monetary policy? | Assignment 4 |
| `labB3_localizacion.ipynb` | B3 | How much access to jobs is given up for cheap land? | Assignment 5 |
| `labB4_titulacion.ipynb` | B4 | Does a property title change work? | Project |
| `labB5_renta_corta.ipynb` | B5 | Do short-term rentals make long-term rents more expensive? | Project |
| `labB6_busqueda.ipynb` | B6 | Does owning a home make it harder to find a job? | Project |

- **A1 and Lab 0** use frozen official series (or synthetic ones, flagged, if you have not frozen yet).
- **A3–B6** start in a *simulated world* with known parameters (`df.attrs["verdad"]`) to check that the estimator recovers the truth; the exercises ask you to repeat it with real data.
- Notebooks are saved **without outputs**; continuous integration runs them from top to bottom.
- Submission: executed notebook, validated measurement sheets and an AI-use statement. Instructions in `en/documentos/tareas/`.
