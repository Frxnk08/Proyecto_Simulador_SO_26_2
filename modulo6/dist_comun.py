"""Modulo 6 - Sistemas distribuidos. Contrato comun (prefijo dist_)."""
from __future__ import annotations

import os
import sys

_AQUI = os.path.dirname(os.path.abspath(__file__))
for _c in ("modulo5", "modulo4", "modulo3", os.path.join("modulo1", "codigo_py")):
    sys.path.insert(0, os.path.abspath(os.path.join(_AQUI, "..", _c)))
sys.path.insert(0, _AQUI)

from virt_comun import CONJUNTO_OFICIAL, es_linux, herramienta_disponible, imprimir_verificaciones  # noqa: E402,F401

# CONTROL: nodos y datos de la PPT / practica dirigida de la semana 13
NODOS_CONTROL = ("Miraflores", "Callao", "Surco")
# PROPIOS: 5 nodos de DeliFIIS (nombres editables solo aqui)
NODOS_DELIFIIS = ("Rimac", "Lince", "SanMiguel", "Comas", "Ate")
# Dueno inicial de cada pedido de M1 (Ate empieza sin pedidos)
DUENOS_PEDIDOS = {"P1": "Rimac", "P2": "Lince", "P3": "SanMiguel", "P4": "Comas"}
RUTA_FICHA_P3 = "/cocina/recetas/fichas/ficha_P3.txt"
HOST = "127.0.0.1"


def pedidos_delifiis() -> list[dict]:
    """P1-P4 de M1 como dicts serializables (sirven para XML-RPC y JSON)."""
    return [{"id": p.id, "pid": p.pid, "descripcion": p.descripcion, "llegada": p.llegada,
             "duracion": p.duracion, "prioridad": p.prioridad, "tamano": p.tamano}
            for p in CONJUNTO_OFICIAL]


def dividir_en_bloques(items: list, k: int) -> list[list]:
    """Parte una lista en k trozos consecutivos de tamano ceil(n/k) (el ultimo puede ser menor)."""
    base = -(-len(items) // k)
    return [items[i * base:(i + 1) * base] for i in range(k)]