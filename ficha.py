"""Ficha de medición: ninguna cifra entra al curso sin declarar cómo se midió.

Campos obligatorios: serie, publicador, anada (vintage y fecha de descarga), unidad, geografia,
frecuencia, transformacion, licencia. Recomendados: deflactor, ciclo, ajuste_estacional,
cobertura, metodo, sesgos, sha256, sintetico.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict

OBLIGATORIOS = ("serie", "publicador", "anada", "unidad", "geografia", "frecuencia",
                "transformacion", "licencia")


@dataclass
class Ficha:
    serie: str
    publicador: str
    anada: str
    unidad: str
    geografia: str
    frecuencia: str
    transformacion: str
    licencia: str
    deflactor: str = "ninguno (nominal)"
    ciclo: str = "no aplica"
    ajuste_estacional: str = "ninguno"
    cobertura: str = ""
    metodo: str = ""
    sesgos: str = ""
    sha256: str = ""
    sintetico: bool = False
    extra: dict = field(default_factory=dict)

    def validar(self) -> list[str]:
        """Devuelve la lista de problemas; vacía si la ficha está completa."""
        problemas = [f"falta {c}" for c in OBLIGATORIOS if not str(getattr(self, c)).strip()]
        if not self.sintetico and not self.sha256:
            problemas.append("serie real sin sha256 de la instantánea")
        if self.transformacion and "ciclo" in self.transformacion.lower() and self.ciclo == "no aplica":
            problemas.append("transformación menciona ciclo pero no declara el filtro")
        return problemas

    def como_dict(self) -> dict:
        d = asdict(self)
        d.update(d.pop("extra"))
        return {k: v for k, v in d.items() if v not in ("", None)}

    def como_markdown(self) -> str:
        filas = "\n".join(f"| {k} | {v} |" for k, v in self.como_dict().items())
        aviso = "\n\n> **DATOS SINTÉTICOS.** No usar para conclusiones." if self.sintetico else ""
        return "| campo | valor |\n|---|---|\n" + filas + aviso

    def _repr_markdown_(self) -> str:  # Jupyter
        return self.como_markdown()
