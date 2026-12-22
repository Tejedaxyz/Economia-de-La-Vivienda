# Hechos empíricos (cifras de documento)

Respaldo tabular del fact sheet del curso (`sitio/hechos.html`, `en/hechos.html`). Son cifras que
no vienen de una API sino de encuestas, boletines e informes: ENVI 2026, Encuesta Intercensal 2025,
ENIGH 2024, Conavi, SHF, BBVA Research, BID, CChC, DANE, FIPE y BCRP.

| Archivo | Contenido |
|---|---|
| `hechos_empiricos.csv` | Una fila por cifra, con su ficha de medición: publicador, añada, unidad, cobertura, sesgos, unidad del curso y URL del documento |
| `deficit_latam.csv` | Déficit habitacional cuantitativo, cualitativo y total por país (BID); columna `consistente` |

```python
from vivienda import datos
h = datos.hechos()                  # hechos_empiricos
d = datos.hechos("deficit_latam")
```

Reglas: corte de información del 22 de diciembre de 2026. Las cifras tomadas de prensa citan a la
fuente oficial que las reporta; verifíquelas contra el documento original antes de usarlas en el
proyecto final. Las series con API equivalentes están en `datos/fuentes.yaml` y se congelan con
`python -m vivienda congelar`.
