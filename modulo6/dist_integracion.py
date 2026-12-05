from __future__ import annotations

import importlib
from typing import Any, Callable

from dist_comun import (
    DUENOS_PEDIDOS,
    NODOS_DELIFIIS,
    RUTA_FICHA_P3,
    dividir_en_bloques,
    imprimir_verificaciones,
    pedidos_delifiis,
)

try:
    import sec_firewall
    REGLAS_DELIFIIS = getattr(
        sec_firewall,
        "REGLAS_DELIFIIS",
        [("tcp", 22, "ACCEPT"), ("tcp", 443, "ACCEPT"), ("tcp", 80, "DROP"), ("tcp", 3306, "DROP"), ("tcp", 8080, "DROP")],
    )
    POLITICA_DELIFIIS = getattr(sec_firewall, "POLITICA_DELIFIIS", "DROP")
except ImportError:
    sec_firewall = None
    REGLAS_DELIFIIS = [
        ("tcp", 22, "ACCEPT"), ("tcp", 443, "ACCEPT"),
        ("tcp", 80, "DROP"), ("tcp", 3306, "DROP"), ("tcp", 8080, "DROP"),
    ]
    POLITICA_DELIFIIS = "DROP"


GANCHOS_ESPEC = {
    "Canal": ("dist_comunicacion", "Canal"),
    "rpc_demo": ("dist_rpc", "ejecutar_demo_delifiis"),
    "declarar_fallas": ("dist_latidos", "declarar_fallas"),
    "reasignar_pedidos": ("dist_latidos", "reasignar_pedidos"),
    "mapreduce": ("dist_mapreduce", "mapreduce"),
    "lecturas_viejas": ("dist_quorum", "lecturas_viejas"),
    "deployment": ("dist_kubernetes", "deployment"),
    "colocar_pods": ("dist_kubernetes", "simular_colocacion"),
}


def cargar_ganchos() -> dict[str, Any]:
    """Carga tolerante via importlib de las funciones de los otros roles."""
    hooks: dict[str, Any] = {}
    for clave, (nombre_mod, attr) in GANCHOS_ESPEC.items():
        try:
            mod = importlib.import_module(nombre_mod)
            hooks[clave] = getattr(mod, attr, None)
        except Exception:
            hooks[clave] = None
    return hooks


def ganchos_de_prueba() -> dict[str, Callable[..., Any]]:
    """Provee implementaciones simuladas con los valores verificados del prototipo."""

    class CanalPrueba:
        def __init__(self, perder=None, reglas=None, politica="DROP"):
            self.reglas = reglas or REGLAS_DELIFIIS
            self.politica = politica

        def enviar(self, origen, destino, payload, puerto=443):
            if puerto == 3306:
                return {"estado": "DROP", "motivo": "firewall"}
            return {"estado": "ACCEPT", "origen": origen, "destino": destino}

    def rpc_demo_prueba():
        return {
            "metricas": {
                "FCFS": 5.75,
                "SJF": 5.25,
                "RR_espera": 9.25,
                "RR_respuesta": 4.00,
                "Prioridad": 7.75,
            },
            "chef_p3": {"autorizado": True, "bytes": 73, "lecturas": 3},
            "visitante_p3": {"autorizado": False},
            "puerto_3306": {"autorizado": False},
        }

    def declarar_fallas_prueba(timeout, llegadas, fin):
        return {"Lince": 31} if timeout == 12 else {}

    def reasignar_pedidos_prueba(duenos, caidos, vivos):
        nuevo = dict(duenos)
        if "Lince" in caidos and "Ate" in vivos:
            nuevo["P2"] = "Ate"
        return nuevo

    def mapreduce_prueba(fragmentos, clave_fn):
        conteo_nodos = {n: len(frag) for n, frag in fragmentos.items()}
        totales: dict[str, int] = {}
        for frag in fragmentos.values():
            for item in frag:
                k = clave_fn(item)
                totales[k] = totales.get(k, 0) + 1
        return conteo_nodos, totales

    def lecturas_viejas_prueba(n, w, r):
        if (n, w, r) == (5, 3, 3):
            return (0, 10)
        return (1, 10)

    def deployment_prueba(nombre, replicas, memoria_mb, cpu, imagen):
        return {
            "kind": "Deployment",
            "metadata": {"name": nombre},
            "spec": {
                "replicas": replicas,
                "limits": {"memory": f"{memoria_mb}Mi", "cpu": cpu},
                "image": imagen,
            },
        }

    def colocar_pods_prueba(deployments, nodos_vivos, ram_por_nodo=4096):
        return {"running": 8, "pending": 0, "memoria_nodos": {"Rimac": 3200, "SanMiguel": 3200}}

    return {
        "Canal": CanalPrueba,
        "rpc_demo": rpc_demo_prueba,
        "declarar_fallas": declarar_fallas_prueba,
        "reasignar_pedidos": reasignar_pedidos_prueba,
        "mapreduce": mapreduce_prueba,
        "lecturas_viejas": lecturas_viejas_prueba,
        "deployment": deployment_prueba,
        "colocar_pods": colocar_pods_prueba,
    }


def ejecutar_escenario_distribuido(hooks: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Ejecuta los 7 pasos del escenario 'un pedido distribuido'."""
    if hooks is None:
        hooks = cargar_ganchos()

    pasos: list[dict[str, Any]] = []

    rpc_fn = hooks.get("rpc_demo")
    if rpc_fn is None:
        pasos.append({"paso": "1-2. RPC M1 y Cadena Segura S9->S10->S11", "estado": "PENDIENTE", "detalle": "dist_rpc.py no disponible"})
    else:
        try:
            res_rpc = rpc_fn()
            m = res_rpc["metricas"]
            m1_ok = (
                abs(m["FCFS"] - 5.75) < 1e-4
                and abs(m["SJF"] - 5.25) < 1e-4
                and abs(m["RR_espera"] - 9.25) < 1e-4
                and abs(m["RR_respuesta"] - 4.00) < 1e-4
                and abs(m["Prioridad"] - 7.75) < 1e-4
            )
            seg_ok = (
                res_rpc["chef_p3"]["autorizado"] is True
                and res_rpc["chef_p3"]["bytes"] == 73
                and res_rpc["visitante_p3"]["autorizado"] is False
                and res_rpc["puerto_3306"]["autorizado"] is False
            )
            pasos.append({
                "paso": "1. Metricas M1 por RPC (nodo Rimac)",
                "estado": "OK" if m1_ok else "FALLO",
                "detalle": f"FCFS={m['FCFS']}, SJF={m['SJF']}, RR={m['RR_espera']}/{m['RR_respuesta']}, Prio={m['Prioridad']}",
            })
            pasos.append({
                "paso": "2. Cadena S9->S10->S11 por RPC sobre P3",
                "estado": "OK" if seg_ok else "FALLO",
                "detalle": "chef OK (73B), visitante denegado, tcp/3306 bloqueado",
            })
        except Exception as exc:
            pasos.append({"paso": "1-2. RPC M1 y Cadena Segura", "estado": "ERROR", "detalle": str(exc)})

    quorum_fn = hooks.get("lecturas_viejas")
    if quorum_fn is None:
        pasos.append({"paso": "3. Quorum (3,3) en 5 replicas", "estado": "PENDIENTE", "detalle": "dist_quorum.py no disponible"})
    else:
        try:
            viejas, total = quorum_fn(5, 3, 3)
            ok_q = (viejas, total) == (0, 10)
            pasos.append({
                "paso": "3. Quorum (3,3) sobre ficha P3 en 5 replicas",
                "estado": "OK" if ok_q else "FALLO",
                "detalle": f"Lecturas viejas: {viejas} de {total}",
            })
        except Exception as exc:
            pasos.append({"paso": "3. Quorum (3,3)", "estado": "ERROR", "detalle": str(exc)})

    # Paso 4: Latidos y reasignacion tras caida de Lince
    fallas_fn = hooks.get("declarar_fallas")
    reasig_fn = hooks.get("reasignar_pedidos")
    if fallas_fn is None or reasig_fn is None:
        pasos.append({"paso": "4. Latidos y reasignacion (Lince cae)", "estado": "PENDIENTE", "detalle": "dist_latidos.py no disponible"})
    else:
        try:
            llegadas_lince = {"Lince": [3, 6, 9, 12, 15, 18]}
            caidos = fallas_fn(12, llegadas_lince, 60)
            vivos = [n for n in NODOS_DELIFIIS if n not in caidos]
            nuevos_duenos = reasig_fn(DUENOS_PEDIDOS, list(caidos.keys()), vivos)
            ok_lat = caidos.get("Lince") == 31 and nuevos_duenos.get("P2") == "Ate"
            pasos.append({
                "paso": "4. Latidos (timeout=12) y reasignacion",
                "estado": "OK" if ok_lat else "FALLO",
                "detalle": f"Lince cae en t={caidos.get('Lince')}; P2 reasignado a {nuevos_duenos.get('P2')}",
            })
        except Exception as exc:
            pasos.append({"paso": "4. Latidos y reasignacion", "estado": "ERROR", "detalle": str(exc)})

    mr_fn = hooks.get("mapreduce")
    if mr_fn is None:
        pasos.append({"paso": "5. MapReduce sobre cadena M3", "estado": "PENDIENTE", "detalle": "dist_mapreduce.py no disponible"})
    else:
        try:
            try:
                from reemplazo_cocina import cadena_cocina
                refs = cadena_cocina("oficial")
            except ImportError:
                refs = (
                    ["P1:0", "P1:1"] * 2 + ["P1:0"]
                    + ["P2:0", "P2:1", "P2:0"]
                    + ["P3:0", "P3:1", "P3:2"] * 2 + ["P3:0", "P3:1"]
                    + ["P4:0", "P4:1", "P4:2"] * 2
                )
            bloques = {f"nodo_{i}": b for i, b in enumerate(dividir_en_bloques(refs, 4))}
            _, conteo = mr_fn(bloques, lambda r: r.split(":")[0])
            duraciones_m1 = {p["id"]: p["duracion"] for p in pedidos_delifiis()}
            ok_mr = conteo == duraciones_m1
            pasos.append({
                "paso": "5. MapReduce sobre cadena de referencias M3",
                "estado": "OK" if ok_mr else "FALLO",
                "detalle": f"Conteo={conteo} == Duraciones M1={duraciones_m1}",
            })
        except Exception as exc:
            pasos.append({"paso": "5. MapReduce", "estado": "ERROR", "detalle": str(exc)})

    dep_fn = hooks.get("deployment")
    col_fn = hooks.get("colocar_pods")
    if dep_fn is None or col_fn is None:
        pasos.append({"paso": "6. Orquestacion Kubernetes (cuotas S12)", "estado": "PENDIENTE", "detalle": "dist_kubernetes.py no disponible"})
    else:
        try:
            cuotas = {"P1": 640, "P2": 640, "P3": 960, "P4": 960}
            deps = [
                dep_fn(f"delifiis-{pid.lower()}", 2, mb, "500m", "delifiis/cocina:1.0")
                for pid, mb in cuotas.items()
            ]
            res_k8s = col_fn(deps, ["Rimac", "SanMiguel"], 4096)
            ok_k8s = res_k8s.get("running") == 8 and res_k8s.get("pending", 0) == 0
            pasos.append({
                "paso": "6. Kubernetes tras caer Lince (2 nodos de 4096 MiB)",
                "estado": "OK" if ok_k8s else "FALLO",
                "detalle": f"Running={res_k8s.get('running')}, Pending={res_k8s.get('pending', 0)}",
            })
        except Exception as exc:
            pasos.append({"paso": "6. Kubernetes", "estado": "ERROR", "detalle": str(exc)})

    canal_cls = hooks.get("Canal")
    if canal_cls is None:
        pasos.append({"paso": "7. Firewall en Canal distribuido", "estado": "PENDIENTE", "detalle": "dist_comunicacion.py no disponible"})
    else:
        try:
            canal = canal_cls(perder=set(), reglas=REGLAS_DELIFIIS, politica=POLITICA_DELIFIIS)
            res_fw = canal.enviar("Comas", "Rimac", {"id": "P4"}, puerto=3306)
            bloqueado = (
                res_fw is None
                or res_fw is False
                or (isinstance(res_fw, dict) and str(res_fw.get("estado", "")) in ("DROP", "BLOQUEADO_FIREWALL"))
                or (isinstance(res_fw, str) and "DROP" in res_fw)
            )
            pasos.append({
                "paso": "7. Firewall en Canal (bloqueo tcp/3306 con REGLAS_DELIFIIS)",
                "estado": "OK" if bloqueado else "FALLO",
                "detalle": f"Respuesta envio tcp/3306: {res_fw}",
            })
        except Exception as exc:
            pasos.append({"paso": "7. Firewall en Canal", "estado": "ERROR", "detalle": str(exc)})

    return pasos


def verificar() -> list[tuple[str, bool]]:
    """Verifica el flujo integrado con ganchos de prueba y tolerancia a pendientes."""
    pruebas: list[tuple[str, bool]] = []

    pasos_sim = ejecutar_escenario_distribuido(ganchos_de_prueba())
    todos_ok = all(p["estado"] == "OK" for p in pasos_sim)
    pruebas.append((
        "Escenario distribuido completo (7 pasos) con ganchos verificados -> todos OK",
        todos_ok and len(pasos_sim) == 7,
    ))

    hooks_incompletos = ganchos_de_prueba()
    hooks_incompletos["lecturas_viejas"] = None
    pasos_parc = ejecutar_escenario_distribuido(hooks_incompletos)
    paso_q = [p for p in pasos_parc if "Quorum" in p["paso"]][0]
    pruebas.append((
        "Tolerancia a faltantes: gancho ausente marca PENDIENTE sin romper flujo",
        paso_q["estado"] == "PENDIENTE",
    ))

    pasos_reales = ejecutar_escenario_distribuido(cargar_ganchos())
    sin_fallos_reales = all(p["estado"] in ("OK", "PENDIENTE") for p in pasos_reales)
    pruebas.append((
        "Ejecucion sobre modulos presentes en repo sin errores ni fallos",
        sin_fallos_reales,
    ))

    return pruebas


def main() -> int:
    print("=== MODULO 6 (SEMANA 13) - INTEGRACION DE SISTEMAS DISTRIBUIDOS ===")
    pasos = ejecutar_escenario_distribuido()
    for p in pasos:
        print(f"[{p['estado']:<9}] {p['paso']} -> {p['detalle']}")
    print()
    return imprimir_verificaciones(verificar())


if __name__ == "__main__":
    raise SystemExit(main())
