# Economía de la Vivienda: México y América Latina

Materiales abiertos y reproducibles del curso *Economía de la Vivienda* (Dr. Leonardo González Tejeda, edición primavera 2027): diapositivas en Quarto, laboratorios en Jupyter, la paquetería `vivienda` y la infraestructura para congelar datos oficiales.

| Contenido | Licencia |
|---|---|
| Diapositivas, notas, enunciados y sitio (`diapositivas/`, `sitio/`, textos de `labs/`) | [CC BY 4.0](LICENSE-CONTENIDO.md) |
| Código (`src/`, `tests/`, `figuras_curso.py`, celdas de código de `labs/`) | [MIT](LICENSE) |
| Datos (`datos/congelados/`) | La de cada publicador; ver [FUENTES.md](FUENTES.md) |

## Estructura

```
Economia-de-La-Vivienda/
├── src/vivienda/          paquetería del curso: datos, filtros, costo de uso, fichas
├── datos/
│   ├── fuentes.yaml       catálogo de fuentes: publicador, API, licencia, ficha
│   ├── congelados/        instantáneas reales + manifiesto.json con sha256
│   ├── prueba/            datos SINTÉTICOS para pruebas y CI (nunca para conclusiones)
│   └── muestras/          respuestas de ejemplo de cada API para probar los lectores
├── labs/                  lab00_costo_uso.ipynb, labA1_indices.ipynb
├── diapositivas/          Quarto reveal.js: tema, A1 completa, GUION.md de A2–B5
├── tests/                 pytest
├── sitio/                 página pública del curso
├── figuras/               salida de figuras_curso.py (no se versiona)
└── figuras_curso.py       regenera todas las figuras sin conexión
```

## Reproducir en tu computadora

```bash
git clone --filter=blob:none https://github.com/Tejedaxyz/Economia-de-La-Vivienda.git
cd Economia-de-La-Vivienda
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
python figuras_curso.py --verificar-datos             # sin conexión
pytest -q
```

Diapositivas (requiere [Quarto](https://quarto.org) ≥ 1.5):

```bash
python diapositivas/_tema/preparar.py                 # una vez: MathJax y fuentes locales
quarto render diapositivas/A1/A1.qmd                  # HTML reveal.js
quarto render diapositivas/A1/A1.qmd --to pdf         # opcional, requiere TinyTeX
```

## Datos: congelar, verificar, nunca depender de la red el día del examen

1. Copia `.env.example` a `.env` y pon tus tokens (Banxico SIE e INEGI son gratuitos, con registro).
2. Revisa en `datos/fuentes.yaml` las entradas con `verificado: false`: identificadores o URL que deben confirmarse en el catálogo del publicador antes de congelar.
3. Congela y verifica:

```bash
python -m vivienda congelar --fuente todas          # descarga, guarda CSV y registra sha256
python -m vivienda verificar                        # recalcula hashes contra el manifiesto
python -m vivienda estado                           # qué series son reales y cuáles sintéticas
```

Si falta una instantánea real, los laboratorios usan la versión sintética de `datos/prueba/` y **cada figura lo dice en su título**. Ninguna conclusión del curso se escribe con datos sintéticos.

## Uso de IA

Cada entrega incluye una declaración breve, en primera persona, de qué se pidió a un asistente de IA y qué se verificó a mano. Ver el sitio del curso.

## Citar

Ver [CITATION.cff](CITATION.cff). Cita la versión etiquetada (tag) que usaste.

## Créditos

La estructura (tres preguntas, bloques A/B, réplica sin conexión, CC BY 4.0 + MIT) sigue el curso de Macroeconomía Avanzada de Jorge Alonso-Ortiz (ITAM). La ficha del curso, soluciones publicadas, notas para docentes y paquete descargable siguen prácticas de MIT OpenCourseWare. Ninguna de las dos instituciones respalda este curso. El curso no incorpora material de OCW (CC BY-NC-SA 4.0) en sus diapositivas; solo lo enlaza.
