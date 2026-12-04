"""Modulo 6 - Llamada a Procedimiento Remoto XML-RPC (Parte B + Nodo Rimac)."""
from __future__ import annotations

import os
import sys
import threading
import xmlrpc.client
import xmlrpc.server
from typing import Any

_AQUI = os.path.dirname(os.path.abspath(__file__))
if _AQUI not in sys.path:
    sys.path.insert(0, _AQUI)

from dist_comun import CONJUNTO_OFICIAL, HOST, RUTA_FICHA_P3, imprimir_verificaciones, pedidos_delifiis
import sec_contrasenas, sec_firewall, sec_integracion
import simulador_planificacion as sp


def _iniciar_rpc(metodos: dict[str, Any], host: str = HOST) -> tuple[xmlrpc.server.SimpleXMLRPCServer, int]:
    srv = xmlrpc.server.SimpleXMLRPCServer((host, 0), logRequests=False)
    for nombre, fn in metodos.items():
        srv.register_function(fn, nombre)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


class ServidorControl:
    """Servidor RPC de control: stock y reserva de platos."""

    def __init__(self, host: str = HOST) -> None:
        self.stock_actual = {"ceviche": 10, "lomo saltado": 6}
        self.srv, self.puerto = _iniciar_rpc({"stock": self.stock, "reservar": self.reservar}, host)

    def stock(self, plato: str) -> int:
        if plato not in self.stock_actual:
            raise KeyError(plato)
        return self.stock_actual[plato]

    def reservar(self, plato: str, cantidad: int) -> int:
        if plato not in self.stock_actual:
            raise KeyError(plato)
        if self.stock_actual[plato] < cantidad:
            raise ValueError("stock insuficiente")
        self.stock_actual[plato] -= cantidad
        return self.stock_actual[plato]

    def detener(self) -> None:
        self.srv.shutdown()
        self.srv.server_close()


def calcular_metricas_m1(algoritmo: str, quantum: int = 4) -> dict[str, Any]:
    """Ejecuta un algoritmo de M1 sobre CONJUNTO_OFICIAL y devuelve promedios."""
    alg = algoritmo.strip().upper()
    mapa = {
        "FCFS": (sp.fcfs, (CONJUNTO_OFICIAL,), "FCFS"),
        "SJF": (sp.sjf_no_expropiativo, (CONJUNTO_OFICIAL,), "SJF no expropiativo"),
        "RR": (sp.round_robin, (CONJUNTO_OFICIAL, quantum), f"Round Robin (q={quantum})"),
        "PRIORIDAD": (sp.prioridad_no_expropiativa, (CONJUNTO_OFICIAL,), "Prioridad no expropiativa"),
    }
    clave = next((k for k in mapa if k in alg), None)
    if clave is None:
        raise KeyError(f"Algoritmo '{algoritmo}' no soportado")
    fn, args, nombre = mapa[clave]
    _, m = fn(*args)
    n = len(m)
    return {
        "algoritmo": nombre,
        "espera": round(sum(x.espera for x in m.values()) / n, 2),
        "respuesta": round(sum(x.respuesta for x in m.values()) / n, 2),
        "retorno": round(sum(x.retorno for x in m.values()) / n, 2),
    }


def obtener_pedido_delifiis(pedido_id: str) -> dict[str, Any]:
    """Devuelve el diccionario del pedido P1-P4 o lanza KeyError."""
    for p in pedidos_delifiis():
        if p["id"].upper() == pedido_id.upper():
            return dict(p)
    raise KeyError(pedido_id)


def ejecutar_leer_ficha(usuario: str, clave: str, ruta: str, puerto: int = 443) -> dict[str, Any]:
    """Cadena de custodia S11->S10->S9 con reglas DeliFIIS, serializable sin None."""
    almacen = sec_contrasenas.crear_almacen(sec_integracion.CLAVES_DEMO)
    sfa = sec_integracion.preparar_sistema()
    hooks = {"evaluar": lambda pr, pt: sec_firewall.evaluar(pr, pt, sec_firewall.REGLAS_DELIFIIS, sec_firewall.POLITICA_DELIFIIS)}
    res = sec_integracion.abrir_ficha_segura(sfa, almacen, usuario, clave, ruta, puerto=puerto, hooks=hooks)
    return {
        "autorizado": bool(res.get("autorizado", False)), "huella": str(res.get("huella") or ""),
        "bytes": int(res.get("bytes", 0)), "lecturas": int(res.get("lecturas", 0)),
        "pasos": [[str(p[0]), str(p[1]), str(p[2])] for p in res.get("pasos", [])],
    }


class ServidorRimac:
    """Nodo Rimac de DeliFIIS exponiendo metricas M1, pedidos y custodia por XML-RPC."""

    def __init__(self, host: str = HOST) -> None:
        self.srv, self.puerto = _iniciar_rpc(
            {"metricas": calcular_metricas_m1, "pedido": obtener_pedido_delifiis, "leer_ficha": ejecutar_leer_ficha},
            host,
        )

    def detener(self) -> None:
        self.srv.shutdown()
        self.srv.server_close()


def crear_cliente_rpc(puerto: int, host: str = HOST) -> xmlrpc.client.ServerProxy:
    return xmlrpc.client.ServerProxy(f"http://{host}:{puerto}", allow_none=False)


def _fault(fn: Any, *args: Any) -> str:
    try:
        fn(*args)
        return ""
    except xmlrpc.client.Fault as err:
        return err.faultString


def ejecutar_demo_delifiis() -> dict[str, Any]:
    """Demo para la integracion: metricas M1 y custodia de la ficha P3 por XML-RPC (nodo Rimac)."""
    srv = ServidorRimac()
    try:
        c = crear_cliente_rpc(srv.puerto)
        rr = c.metricas("RR")
        claves = sec_integracion.CLAVES_DEMO
        ficha = RUTA_FICHA_P3
        return {
            "metricas": {
                "FCFS": c.metricas("FCFS")["espera"], "SJF": c.metricas("SJF")["espera"],
                "RR_espera": rr["espera"], "RR_respuesta": rr["respuesta"],
                "Prioridad": c.metricas("PRIORIDAD")["espera"],
            },
            "chef_p3": c.leer_ficha("chef", claves["chef"], ficha),
            "visitante_p3": c.leer_ficha("visitante", claves["visitante"], ficha),
            "puerto_3306": c.leer_ficha("chef", claves["chef"], ficha, 3306),
        }
    finally:
        srv.detener()


def verificar() -> list[tuple[str, bool]]:
    """Ejecuta las pruebas de verificacion de control y del nodo Rimac por XML-RPC."""
    ctrl = ServidorControl()
    c_ctrl = crear_cliente_rpc(ctrl.puerto)
    v1, v2 = c_ctrl.stock("ceviche") == 10, c_ctrl.reservar("ceviche", 3) == 7
    f_stock, f_pizza = _fault(c_ctrl.reservar, "ceviche", 20), _fault(c_ctrl.stock, "pizza")
    ctrl.detener()

    conn_refused = False
    try:
        c_ctrl.stock("ceviche")
    except (ConnectionRefusedError, OSError):
        conn_refused = True

    rimac = ServidorRimac()
    cli = crear_cliente_rpc(rimac.puerto)
    try:
        fcfs, sjf, rr, prio = cli.metricas("FCFS"), cli.metricas("SJF"), cli.metricas("RR", 4), cli.metricas("Prioridad")
        p3, f_p99 = cli.pedido("P3"), _fault(cli.pedido, "P99")
        r_chef = cli.leer_ficha("chef", "Chef-Demo-2026", RUTA_FICHA_P3, 443)
        r_ayu = cli.leer_ficha("ayudante", "ceviche123", RUTA_FICHA_P3, 443)
        r_vis = cli.leer_ficha("visitante", "ceviche123", RUTA_FICHA_P3, 443)
        r_pwd = cli.leer_ficha("chef", "clave_erronea", RUTA_FICHA_P3, 443)
        r_fw = cli.leer_ficha("chef", "Chef-Demo-2026", RUTA_FICHA_P3, 3306)
    finally:
        rimac.detener()

    huella = "f166fbb2571aed184b5b450d05b107449a131f1f1ca8819a3a56781ba68586bf"
    return [
        ("CONTROL: RPC stock('ceviche') devuelve 10 unidades", v1),
        ("CONTROL: RPC reservar('ceviche', 3) actualiza stock a 7", v2),
        ("CONTROL: RPC reservar exceso lanza Fault con ValueError: stock insuficiente", "ValueError" in f_stock and "stock insuficiente" in f_stock),
        ("CONTROL: RPC plato inexistente ('pizza') lanza Fault con KeyError", "KeyError" in f_pizza and "pizza" in f_pizza),
        ("CONTROL: RPC con servidor apagado produce ConnectionRefusedError", conn_refused),
        ("PROPIO: Nodo Rimac sirve metricas de M1 por RPC (FCFS=5.75, SJF=5.25, RR=9.25/4.00, Prioridad=7.75)",
         fcfs["espera"] == 5.75 and sjf["espera"] == 5.25 and rr["espera"] == 9.25 and rr["respuesta"] == 4.00 and prio["espera"] == 7.75),
        ("PROPIO: Nodo Rimac sirve pedido P3 (Anticuchos, llegada=2, duracion=8, prioridad=1, tamano=3)",
         p3["descripcion"] == "Anticuchos" and p3["llegada"] == 2 and p3["duracion"] == 8 and p3["prioridad"] == 1 and p3["tamano"] == 3),
        ("PROPIO: Nodo Rimac responde Fault KeyError ante pedido inexistente", "KeyError" in f_p99),
        ("PROPIO: Cadena de custodia por RPC (chef/ayudante autorizado=True, 73 bytes, 3 lecturas)",
         all(r["autorizado"] and r["bytes"] == 73 and r["lecturas"] == 3 and r["huella"] == huella for r in (r_chef, r_ayu))),
        ("PROPIO: Cadena de custodia por RPC deniega visitante (permisos), clave errada y puerto 3306 (firewall)",
         not r_vis["autorizado"] and any(p[:2] == ["permisos", "DENEGADO"] for p in r_vis["pasos"])
         and not r_pwd["autorizado"] and any(p[:2] == ["autenticacion", "DENEGADO"] for p in r_pwd["pasos"])
         and not r_fw["autorizado"] and any(p[:2] == ["firewall", "DENEGADO"] for p in r_fw["pasos"])),
    ]


def main() -> None:
    imprimir_verificaciones(verificar())


if __name__ == "__main__":
    main()
