# Economía de la Vivienda: México y América Latina

**Español** · [English](README.en.md)

[![Abrir en GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Tejedaxyz/Economia-de-La-Vivienda?quickstart=1) · **Tutor socrático con GitHub Copilot:** ver [TUTOR.md](TUTOR.md)

Materiales abiertos y reproducibles del curso *Economía de la Vivienda* (Dr. Leonardo González Tejeda, edición primavera 2027): diapositivas en Quarto, laboratorios en Jupyter, la paquetería `vivienda` y la infraestructura para congelar datos oficiales.

| Contenido | Licencia |
|---|---|
| Diapositivas, notas, enunciados y sitio (`diapositivas/`, `sitio/`, textos de `labs/` y `libro/`) | [CC BY 4.0](LICENSE-CONTENIDO.md) |
| Código (`src/`, `tests/`, `figuras_curso.py`, celdas de código de `labs/`) | [MIT](LICENSE) |
| Datos (`datos/congelados/`) | La de cada publicador; ver [FUENTES.md](FUENTES.md) |

## Estructura

```
Economia-de-La-Vivienda/
├── src/vivienda/          paquetería: datos, filtros, costo de uso, fichas, espacial,
│                          econometría (LP, DML, DiD, RD) y mundos simulados
├── datos/
│   ├── fuentes.yaml       catálogo de fuentes: publicador, API, licencia, ficha
│   ├── congelados/        instantáneas reales + manifiesto.json con sha256
│   ├── prueba/            datos SINTÉTICOS para pruebas y CI (nunca para conclusiones)
│   ├── muestras/          respuestas de ejemplo de cada API para probar los lectores
│   └── hechos/            cifras de documento con su ficha (respaldo del fact sheet)
├── evaluacion/            banco de práctica de A1–A3 con su catálogo de objetivos y errores conceptuales; genera sitio/practica.html y paquetes para Canvas
├── labs/                  12 laboratorios: lab00 (costo de uso), A1, A3–A6, B1–B6
├── diapositivas/          Quarto reveal.js: tema y las 12 unidades (A1–A6, B1–B6)
├── documentos/            anexo matemático y enunciados de las Tareas 1–5 (Quarto HTML)
├── libro/                 Lecciones de Economía de la Vivienda y del Trabajo (LaTeX, español e inglés)
├── tests/                 pytest
├── sitio/                 página pública del curso, fact sheet empírico (hechos.html) y práctica (practica.html)
├── en/                    versión en inglés con la misma estructura: index.html, hechos.html,
│                          diapositivas/, documentos/ y labs/
├── figuras/               salida de figuras_curso.py: es en figuras/, en en figuras/en/ (no se versiona)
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
quarto render diapositivas                            # las 12 presentaciones
quarto render documentos                              # anexo matemático y tareas
quarto render en/diapositivas && quarto render en/documentos   # versión en inglés
quarto render diapositivas/A1/A1.qmd --to pdf         # opcional, requiere TinyTeX
bash libro/compilar.sh                                   # los dos PDF del libro, requiere LaTeX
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

Las cifras de documento (encuestas, boletines, informes) viven en `datos/hechos/` con su ficha de medición y alimentan el [fact sheet empírico](https://tejedaxyz.github.io/Economia-de-La-Vivienda/hechos.html) del sitio (`sitio/hechos.html`, `en/hechos.html`).

## Laboratorios: primero el mundo simulado

Cada laboratorio de A3 a B6 empieza en un mundo simulado (`vivienda.simulaciones`) con parámetros verdaderos conocidos y comprueba que el estimador los recupera; `tests/test_modelos.py` lo verifica en cada cambio. Después se repite con datos reales congelados. Ninguna cifra de un mundo simulado describe a México ni a la región.

Sitio publicado: https://tejedaxyz.github.io/Economia-de-La-Vivienda/ · en inglés: https://tejedaxyz.github.io/Economia-de-La-Vivienda/en/

## Práctica y evaluación formativa

`evaluacion/` reúne un banco de 46 reactivos de práctica para A1–A3, bilingüe, ligado a los objetivos de aprendizaje (`objetivos.yaml`) y a un catálogo de errores conceptuales (`errores.yaml`): cada distractor encarna un error, y la retroalimentación remite a la diapositiva donde está la idea. `python evaluacion/construir.py` valida el banco y genera la [página de práctica](https://tejedaxyz.github.io/Economia-de-La-Vivienda/practica.html) (`sitio/practica.html`, `en/practica.html`); con `--qti carpeta/` produce paquetes QTI para importar en Canvas.

El **inventario conceptual** (24 reactivos, antes y después del curso) no se publica en el repositorio, para no invalidar la medición; quien imparta el curso puede pedirlo al autor. `evaluacion/analizar_inventario.py` calcula la ganancia normalizada de Hake, el avance por objetivo y la frecuencia de cada error conceptual antes y después.

El **examen de posicionamiento** ([«¿Desde dónde empiezo?»](https://tejedaxyz.github.io/Economia-de-La-Vivienda/nivel.html)) son 20 reactivos encadenados en un caso, de nivel básico a muy avanzado (`evaluacion/posicionamiento.yaml`). Discute cada solución, conecta la idea con otros campos y termina en un tablero con el nivel de entrada, fortalezas por dimensión, mapa de unidades y una ruta de estudio según perfil, objetivo y horas disponibles.

Los laboratorios 0, A1 y A3 traen celdas «Comprueba tu comprensión» (`vivienda.autoevaluacion.comprobar`): dicen si una respuesta calculada a mano es correcta y, si no, dan una pista, sin revelar el valor.

## Pulso de la disciplina

[«Pulso de la disciplina»](https://tejedaxyz.github.io/Economia-de-La-Vivienda/pulso.html) muestra con datos abiertos qué tan relevante es el enfoque del curso fuera del aula: producción científica por año, región y método (OpenAlex), índices oficiales de precios de vivienda y sus métodos declarados (BIS), e interés de búsqueda (foto fija de Google Trends, con sus cambios de medición señalados). El flujo de Pages lo renueva cada lunes con `datos/pulso/actualizar.py`; `sitio/construir_pulso.py` genera las páginas en español e inglés y cada gráfica trae su ficha de medición.

## Grafo de la narrativa

[«Grafo de la narrativa»](https://tejedaxyz.github.io/Economia-de-La-Vivienda/grafo.html) muestra hacia dónde va la conversación mundial sobre vivienda y quién la mueve: un mapa de 19 narrativas por tamaño y momento, la presencia de América Latina en cada una, la red de coautoría entre las instituciones más activas (con sus puentes) y los marcos con que los bancos centrales hablan de vivienda (discursos del BIS). Separa predicción, juicio y acción: termina en huecos y ventajas regionales ligados a las unidades del curso. Datos: `datos/grafo/actualizar.py` (OpenAlex y BIS, renovados cada lunes); página: `sitio/construir_grafo.py`.

## Métricas y privacidad

El sitio cuenta su uso de forma anónima con [GoatCounter](https://www.goatcounter.com) (código abierto, sin cookies). El módulo `sitio/medios/analitica.js` se inserta al publicar en todas las páginas: portada, fact sheet, práctica, examen de nivel, diapositivas, anexo y tareas, en los dos idiomas. Se activa al poner el código de la cuenta en `CODIGO`; vacío, no envía nada.

- **Qué se registra:** visitas por página, país, dispositivo y sitio de origen; en el examen de posicionamiento, inicios, avance (preguntas 5, 10, 15 y 20), perfil y objetivo declarados, nivel de entrada y preguntas falladas o respondidas con «No lo sé»; en la práctica, rondas, rondas terminadas y reactivos fallados; descargas del libro y salidas a laboratorios y Codespaces.
- **Qué no se registra:** nombres, correos, respuestas completas ni identificadores. No se puede reconstruir el recorrido de una persona.
- **Se respeta** «Do Not Track» y Global Privacy Control: con ellos activos no se envía nada.
- **Las estadísticas son públicas:** [vivienda.goatcounter.com](https://vivienda.goatcounter.com/) (se actualizan cada hora).

El tráfico del repositorio (vistas, clones, sitios de referencia y rutas) se guarda cada lunes en `datos/trafico/` con el flujo `trafico`, porque GitHub solo conserva 14 días. Necesita el secreto `TRAFICO_TOKEN`: un token fine-grained limitado a este repositorio, con permiso *Administration: Read-only*.

## Curso bilingüe

Todo el material existe en español e inglés: sitio, 12 presentaciones, anexo matemático, 5 tareas, 12 laboratorios y el libro. La versión en inglés vive en `en/` con la misma estructura, y cada página publicada tiene un selector **ES | EN** que lleva a la página equivalente. Las figuras se generan en ambos idiomas (`figuras_curso.py --idioma es|en|ambos`; en código, `vivienda.graficas.estilo("en")`). Los nombres de funciones, variables y campos de la ficha de medición quedan en español en ambas versiones, porque son la interfaz de la paquetería `vivienda`. `tests/test_bilingue.py` comprueba que cada material en español tenga su par en inglés con la misma estructura.

## Uso de IA

Cada entrega incluye una declaración breve, en primera persona, de qué se pidió a un asistente de IA y qué se verificó a mano. Ver el sitio del curso.

## Citar

Ver [CITATION.cff](CITATION.cff). Cita la versión etiquetada (tag) que usaste.

## Créditos

La estructura (tres preguntas, bloques A/B, réplica sin conexión, CC BY 4.0 + MIT) sigue el curso de Macroeconomía Avanzada de Jorge Alonso-Ortiz (ITAM). La ficha del curso, soluciones publicadas, notas para docentes y paquete descargable siguen prácticas de MIT OpenCourseWare. Ninguna de las dos instituciones respalda este curso. El curso no incorpora material de OCW (CC BY-NC-SA 4.0) en sus diapositivas; solo lo enlaza.
