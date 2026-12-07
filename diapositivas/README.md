# Diapositivas

Quarto reveal.js con el tema del curso. Se generan con código y datos congelados; nada se dibuja a mano.

```bash
python diapositivas/_tema/preparar.py       # una vez: descarga MathJax y fuentes (npm) para trabajar sin conexión
quarto render diapositivas                  # las 11 presentaciones
quarto render diapositivas/A3/A3.qmd        # una sola unidad
```

- `A1/` … `B5/`: una carpeta por unidad con su `.qmd`; las figuras salen de `figuras_curso.py` y `figuras_modelos.py`.
- `GUION.md`: guion original de A2–B5, conservado como índice temático.
- `_tema/documento.scss`: estilo de los documentos (anexo matemático y tareas).
- `_tema/vivienda.scss`: identidad visual (blanco, negro, concreto, amarillo de obra).
- `_tema/preparar.py`: genera `_tema/fuentes.html` (Hanken Grotesk y JetBrains Mono, SIL OFL 1.1) y `_tema/mathjax/` (MathJax 3.2.2, Apache-2.0), con sus licencias. No se suben al repositorio.

Exportar a PDF: abre el HTML en Chrome, agrega `?print-pdf` a la URL e imprime a PDF.
Licencia del contenido: CC BY 4.0.
