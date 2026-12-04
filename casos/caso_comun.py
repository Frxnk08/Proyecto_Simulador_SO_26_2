"""Semana 14 - Casos de estudio (Linux, Windows, macOS). Contrato comun (prefijo caso_)."""
from __future__ import annotations

import os
import sys

_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(_AQUI, "..", "modulo6")))  # trae modulo1..5 via dist_comun
sys.path.insert(0, _AQUI)

from dist_comun import es_linux, herramienta_disponible, imprimir_verificaciones  # noqa: E402,F401

SISTEMAS = ("Linux", "Windows", "macOS")
RAIZ_REPO = os.path.abspath(os.path.join(_AQUI, ".."))
RUTA_MOSTRADOR = os.path.join(RAIZ_REPO, "modulo1", "codigo_c", "mostrador")  # ejecutable C de M1 (solo Linux)


def leer_texto(ruta: str) -> str | None:
    """Devuelve el texto del archivo o None si no existe o no se puede leer (p. ej. fuera de Linux)."""
    try:
        with open(ruta, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None

