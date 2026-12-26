# Evaluación formativa · A1–A3

| Archivo | Contenido |
|---|---|
| `objetivos.yaml` | Objetivos de aprendizaje de A1–A3, como los enuncian las diapositivas |
| `errores.yaml` | Catálogo de errores conceptuales; el tutor socrático usa los mismos códigos |
| `banco_A1.yaml` … `banco_A3.yaml` | Banco de práctica bilingüe: cada distractor lleva su código de error y cada opción su retroalimentación y la diapositiva a la que remite |
| `anclas.yaml` | Identificador de cada diapositiva publicada, para enlazar los reactivos |
| `construir.py` | Valida el banco, genera `sitio/practica.html` y `en/practica.html`, y exporta paquetes QTI para Canvas |
| `posicionamiento.yaml`, `construir_nivel.py` | Examen de posicionamiento: 20 reactivos encadenados en un caso y el tablero con la ruta de estudio (`sitio/nivel.html`, `en/nivel.html`) |
| `analizar_inventario.py` | Ganancia normalizada de Hake, avance por objetivo y errores conceptuales antes y después |

```bash
python evaluacion/construir.py                      # valida y regenera las páginas de práctica
python evaluacion/construir.py --qti salida/        # además, paquetes QTI por unidad e idioma
```

## Reglas para escribir reactivos

- Cuatro opciones, una correcta. En el YAML la correcta va primero; `construir.orden_entrega` reparte su posición al exportar.
- Cada distractor encarna un error de `errores.yaml`: si un distractor no corresponde a ningún error, falta un error en el catálogo o sobra el distractor.
- La retroalimentación explica por qué, no solo si; nunca más de dos frases.
- Las opciones tienen longitud y estructura parecidas, para que la correcta no se delate.
- `tests/test_evaluacion.py` falla si un reactivo está incompleto, si una diapositiva citada no está en `anclas.yaml` o si las páginas no están al día.

## El inventario conceptual no vive aquí

El inventario de 24 reactivos que se aplica antes y después del curso es privado: si se publicara, los estudiantes podrían verlo antes de la prueba inicial y la medición dejaría de servir. Usa el mismo formato y los mismos catálogos; se pasa a `construir.py --inventario RUTA` y a `analizar_inventario.py --inventario RUTA`. Quien imparta el curso puede pedirlo al autor.
