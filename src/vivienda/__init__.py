"""Paquetería del curso Economía de la Vivienda: México y América Latina.

Módulos:
    datos       catálogo de fuentes, descarga, congelado con sha256, verificación y carga
    lectores    parsers de las respuestas de cada API (Banxico SIE, INEGI BIE, BCB SGS, BIS)
    sinteticos  datos de práctica deterministas, siempre marcados como sintéticos
    filtros     filtro de Hamilton (2018) y HP, con la misma interfaz
    costo_uso   costo de uso (Poterba, 1984) y precio fundamental
    ficha       ficha de medición: validación y presentación
    graficas    estilo de figuras del curso
    espacial    pesos W, I de Moran, SAR por MV e impactos, bloques espaciales
    econometria proyecciones locales, DML, DiD escalonado, RD local
    simulaciones mundos simulados con parámetros conocidos para los laboratorios A3-B6
    busqueda    modelos de búsqueda: tenencia, movilidad y desempleo (B6)
"""

__version__ = "0.1.0"

from .costo_uso import costo_uso, precio_fundamental, descomponer  # noqa: F401
from .filtros import hamilton, hp  # noqa: F401
from .ficha import Ficha  # noqa: F401
from .datos import cargar, estado  # noqa: F401
