"""Modulo 6 - Comunicacion y paso de mensajes (Parte A + canal deterministico)."""
from __future__ import annotations

import multiprocessing
import os
import sys
from typing import Any

_AQUI = os.path.dirname(os.path.abspath(__file__))
if _AQUI not in sys.path:
    sys.path.insert(0, _AQUI)

from dist_comun import DUENOS_PEDIDOS, imprimir_verificaciones, pedidos_delifiis
import sec_firewall

STOCK = 10


def _worker_memoria(cola: Any) -> None:
    global STOCK
    STOCK = 7
    cola.put((os.getpid(), STOCK))


def clasificar_comunicacion(bloquea: bool, parece_local: bool) -> str:
    """Devuelve 'rpc' si parece local; si no, 'sincrono' o 'asincrono'."""
    if parece_local:
        return "rpc"
    return "sincrono" if bloquea else "asincrono"


def clasificar_fallo(nodo_responde: bool, mensaje_llega: bool,
                     grupos_aislados: bool, dato_erroneo: bool) -> tuple[str, str]:
    """Clasifica el fallo por prioridad y devuelve (tipo, respuesta)."""
    if dato_erroneo:
        return ("bizantino", "verificar con otros nodos y firmar")
    if grupos_aislados:
        return ("particion", "quorum")
    if not mensaje_llega:
        return ("perdida", "confirmaciones y reintentos")
    if not nodo_responde:
        return ("caida", "replicar y reasignar el trabajo")
    return ("ninguno", "operacion normal")


SITUACIONES_CONTROL = [
    (True, False, "sincrono"), (False, False, "asincrono"), (True, True, "rpc"),
    (False, False, "asincrono"), (True, False, "sincrono"),
]
SITUACIONES_PROPIAS = [
    ("Ate pide por RPC ficha P3 a Rimac como local", True, True, "rpc"),
    ("Rimac consulta sincronicamente a Lince por P2", True, False, "sincrono"),
    ("SanMiguel avisa asincronamente despacho de P3", False, False, "asincrono"),
    ("Comas emite alerta asincrona de insumos para P4", False, False, "asincrono"),
]
FALLOS_CONTROL = [
    (False, True, False, False, "caida", "replicar y reasignar el trabajo"),
    (True, False, False, False, "perdida", "confirmaciones y reintentos"),
    (True, True, True, False, "particion", "quorum"),
    (True, True, False, True, "bizantino", "verificar con otros nodos y firmar"),
]


class Canal:
    """Canal deterministico con simulacion de perdidas, duplicados y firewall."""

    def __init__(self, perder: set[int] | None = None,
                 reglas: list | None = None, politica: str = "DROP") -> None:
        self.perder = set(perder) if perder is not None else {2, 5}
        self.reglas = reglas if reglas is not None else sec_firewall.REGLAS_DELIFIIS
        self.politica = politica
        self.envios_totales = 0
        self.entregados_por_destino: dict[str, list[dict]] = {}
        self.ids_recibidos_por_destino: dict[str, set[str]] = {}

    def enviar(self, origen: str, destino: str, payload: dict, puerto: int = 443) -> dict:
        """Envia un mensaje aplicando firewall, perdidas y control de duplicados."""
        self.envios_totales += 1
        n = self.envios_totales

        if sec_firewall.evaluar("tcp", puerto, self.reglas, self.politica) != "ACCEPT":
            return {"ok": False, "ack": False, "envio_n": n, "estado": "BLOQUEADO_FIREWALL"}
        if n in self.perder:
            return {"ok": False, "ack": False, "envio_n": n, "estado": "PERDIDO"}

        ids = self.ids_recibidos_por_destino.setdefault(destino, set())
        entregados = self.entregados_por_destino.setdefault(destino, [])
        pid = str(payload.get("id", ""))
        if pid and pid in ids:
            return {"ok": True, "ack": True, "envio_n": n, "estado": "DUPLICADO_IGNORADO"}

        if pid:
            ids.add(pid)
        entregados.append(payload)
        return {"ok": True, "ack": True, "envio_n": n, "estado": "ENTREGADO"}

    def enviar_con_reintentos(self, origen: str, destino: str, payload: dict,
                              puerto: int = 443, max_intentos: int = 4) -> dict:
        """Reintenta hasta recibir ACK o agotar max_intentos."""
        intentos, ultimo = 0, {}
        while intentos < max_intentos:
            intentos += 1
            ultimo = self.enviar(origen, destino, payload, puerto=puerto)
            if ultimo.get("estado") == "BLOQUEADO_FIREWALL" or ultimo.get("ack"):
                break
        return {"entregado": ultimo.get("ack", False), "intentos": intentos,
                "ultimo_estado": ultimo.get("estado", ""), "payload_id": payload.get("id")}


def demostrar_memoria_no_compartida() -> dict:
    """Demuestra aislamiento de memoria entre procesos usando spawn."""
    ctx = multiprocessing.get_context("spawn")
    cola = ctx.Queue()
    proc = ctx.Process(target=_worker_memoria, args=(cola,))
    proc.start()
    hijo_pid, stock_hijo = cola.get(timeout=10)
    proc.join(timeout=5)
    return {"stock_padre": STOCK, "stock_hijo": stock_hijo, "pid_distinto": hijo_pid != os.getpid()}


def verificar() -> list[tuple[str, bool]]:
    """Ejecuta las pruebas de verificacion de dist_comunicacion.py."""
    pedidos = pedidos_delifiis()
    canal = Canal(perder={2, 5}, reglas=sec_firewall.REGLAS_DELIFIIS, politica="DROP")
    intentos = [
        canal.enviar_con_reintentos(DUENOS_PEDIDOS.get(p["id"], "Rimac"), "Central", p, 443, 4)["intentos"]
        for p in pedidos
    ]
    mem = demostrar_memoria_no_compartida()
    dup = canal.enviar("Rimac", "Central", pedidos[0], puerto=443)
    fw = canal.enviar("Rimac", "Central", pedidos[0], puerto=3306)

    return [
        ("CONTROL: Clasificacion de 5 situaciones de comunicacion (sincrono, asincrono, rpc)",
         all(clasificar_comunicacion(b, l) == esp for b, l, esp in SITUACIONES_CONTROL)),
        ("PROPIO: Clasificacion de 4 situaciones DeliFIIS con pedidos M1",
         all(clasificar_comunicacion(b, l) == esp for _, b, l, esp in SITUACIONES_PROPIAS)),
        ("CONTROL: Clasificacion de 4 tipos de fallos (caida, perdida, particion, bizantino)",
         all(clasificar_fallo(nr, ml, ga, de) == (te, re) for nr, ml, ga, de, te, re in FALLOS_CONTROL)),
        ("PROPIO: Memoria no compartida demostrada con multiprocessing spawn (padre=10, hijo=7)",
         mem == {"stock_padre": 10, "stock_hijo": 7, "pid_distinto": True}),
        ("SIMULADOR: Canal con perdida {2,5} entrega los 4 pedidos de M1 con 6 intentos totales",
         intentos == [1, 2, 1, 2] and sum(intentos) == 6 and len(canal.entregados_por_destino["Central"]) == 4),
        ("SIMULADOR: Canal descarta entregas duplicadas del mismo pedido",
         dup["estado"] == "DUPLICADO_IGNORADO" and len(canal.entregados_por_destino["Central"]) == 4),
        ("SIMULADOR: Canal bloquea envio al puerto 3306 por regla DROP de firewall",
         fw["estado"] == "BLOQUEADO_FIREWALL" and fw["ok"] is False),
    ]


def main() -> None:
    imprimir_verificaciones(verificar())


if __name__ == "__main__":
    main()
