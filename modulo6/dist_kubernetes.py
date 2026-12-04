"""Modulo 6 - Kubernetes simulado (Parte E de la practica de la semana 13).

Genera manifiestos Deployment (texto), usa las cuotas de memoria de S12 y simula
la colocacion de pods en nodos. kubectl NO esta instalado: los comandos solo se
imprimen como texto y estan marcados NO VERIFICADO.
"""

from __future__ import annotations

import json

from dist_comun import imprimir_verificaciones
from virt_comandos import comando_docker_servicio
from virt_limites import cuotas_delifiis

CAPACIDAD_NODO_MB = 4096  # supuesto propio: memoria de cada nodo
NODOS_K8S = ["Rimac", "Lince", "SanMiguel"]


def deployment(nombre: str, replicas: int, memoria_mb: int, cpu: str, imagen: str) -> dict:
    if replicas < 0 or memoria_mb <= 0:
        raise ValueError("replicas >= 0 y memoria_mb > 0")
    return {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": nombre},
        "spec": {
            "replicas": replicas,
            "selector": {"matchLabels": {"app": nombre}},
            "template": {
                "metadata": {"labels": {"app": nombre}},
                "spec": {"containers": [{
                    "name": "web",
                    "image": imagen,
                    "resources": {"limits": {"memory": f"{memoria_mb}Mi", "cpu": cpu}},
                }]},
            },
        },
    }


def _escalar(valor: str) -> str:
    plano = valor and valor[0].isalpha() and all(c.isalnum() or c in "-_./:" for c in valor)
    return valor if plano and valor not in ("true", "false", "null") else json.dumps(valor)


def a_yaml(dato, sangria: int = 0) -> str:
    """Convierte dict/list/str/int a YAML en bloque (sin librerias)."""
    pad = "  " * sangria
    lineas: list[str] = []
    if isinstance(dato, dict):
        for k, v in dato.items():
            if isinstance(v, (dict, list)):
                lineas.append(f"{pad}{k}:")
                lineas.append(a_yaml(v, sangria + 1))
            else:
                lineas.append(f"{pad}{k}: {_escalar(v) if isinstance(v, str) else v}")
    else:  # lista
        for item in dato:
            sub = a_yaml(item, sangria + 1).split("\n")
            sub[0] = f"{pad}- " + sub[0].lstrip()
            lineas.extend(sub)
    return "\n".join(lineas)


def validar_manifiesto(d: dict) -> tuple[bool, str]:
    """Valida con JSON y, si PyYAML esta instalado, tambien con YAML. Devuelve (ok, detalle)."""
    ok_json = json.loads(json.dumps(d)) == d
    try:
        import yaml  # type: ignore
    except ImportError:
        return ok_json, "JSON ok; YAML OMITIDO (PyYAML no instalado)"
    return ok_json and yaml.safe_load(a_yaml(d)) == d, "JSON y YAML validados"


def comandos_kubectl(nombre: str, archivo: str, nuevas: int) -> list[str]:
    """Comandos como texto. NO VERIFICADO: kubectl no esta instalado."""
    return [f"kubectl apply -f {archivo}", f"kubectl scale deployment {nombre} --replicas={nuevas}",
            "kubectl get pods"]


def servicios_delifiis(replicas: int = 2) -> list[dict]:
    """Un servicio por pedido P1-P4 con la cuota de memoria de S12."""
    return [{"nombre": f"delifiis-{p.lower()}", "memoria_mb": mb, "replicas": replicas}
            for p, mb in cuotas_delifiis().items()]


def manifiestos_delifiis(servicios: list[dict], cpu: str = "250m") -> list[dict]:
    return [deployment(s["nombre"], s["replicas"], s["memoria_mb"], cpu, "nginx:1.27") for s in servicios]


def escalar(servicios: list[dict], nombre: str, replicas: int) -> list[dict]:
    return [dict(s, replicas=replicas) if s["nombre"] == nombre else dict(s) for s in servicios]


def colocar_pods(servicios: list[dict], nodos: list[str], capacidad: int = CAPACIDAD_NODO_MB):
    """Cada pod va al nodo con menos memoria comprometida donde quepa (empate: orden de nodos).

    Devuelve (asignacion {pod: nodo}, pendientes [pod], usado {nodo: MB}).
    """
    usado = {n: 0 for n in nodos}
    asignacion: dict[str, str] = {}
    pendientes: list[str] = []
    for s in servicios:
        for i in range(s["replicas"]):
            pod = f"{s['nombre']}-{i}"
            caben = [n for n in nodos if usado[n] + s["memoria_mb"] <= capacidad]
            if not caben:
                pendientes.append(pod)
                continue
            nodo = min(caben, key=lambda n: (usado[n], nodos.index(n)))
            usado[nodo] += s["memoria_mb"]
            asignacion[pod] = nodo
    return asignacion, pendientes, usado

def simular_colocacion(manifiestos: list[dict], nodos: list[str], capacidad: int = CAPACIDAD_NODO_MB) -> dict:
    """Coloca los pods de una lista de manifiestos Deployment. Devuelve running, pending y MB por nodo."""
    servicios = []
    for m in manifiestos:
        lim = m["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"]["memory"]
        servicios.append({"nombre": m["metadata"]["name"], "memoria_mb": int(lim.rstrip("Mi")),
                          "replicas": m["spec"]["replicas"]})
    asignacion, pendientes, usado = colocar_pods(servicios, nodos, capacidad)
    return {"running": len(asignacion), "pending": len(pendientes), "memoria_nodos": usado}

def _mb_docker(servicio: dict) -> int:
    """Extrae los MB de --memory del comando docker de S12 (verificacion cruzada)."""
    cmd = comando_docker_servicio(servicio["nombre"], "nginx:1.27", memoria_mb=servicio["memoria_mb"])
    partes = cmd.split()
    return int(partes[partes.index("--memory") + 1].rstrip("m"))


def verificar() -> list[tuple[str, bool]]:
    res: list[tuple[str, bool]] = []
    # CONTROL (practica): Deployment pedidos con 4 replicas
    ctl = deployment("pedidos", 4, 128, "250m", "nginx:1.27")
    lim = ctl["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"]
    res.append(("CONTROL practica: 4 replicas", ctl["spec"]["replicas"] == 4))
    res.append(("CONTROL practica: limits 128Mi y 250m", lim == {"memory": "128Mi", "cpu": "250m"}))
    res.append(("CONTROL practica: comando de escala a 6",
                comandos_kubectl("pedidos", "pedidos.yaml", 6)[1] == "kubectl scale deployment pedidos --replicas=6"))
    res.append(("CONTROL practica: manifiesto valido", validar_manifiesto(ctl)[0]))
    res.append(("CONTROL PPT: 3 replicas", deployment("pedidos", 3, 128, "250m", "nginx:1.27")["spec"]["replicas"] == 3))
    # PROPIO: cuotas de S12
    svc = servicios_delifiis()
    res.append(("PROPIO cuotas S12 = 640/640/960/960 MB", [s["memoria_mb"] for s in svc] == [640, 640, 960, 960]))
    mans = manifiestos_delifiis(svc)
    res.append(("PROPIO manifiestos validos", all(validar_manifiesto(m)[0] for m in mans)))
    res.append(("PROPIO memoria del manifiesto = memoria del comando docker de S12",
                all(f"{_mb_docker(s)}Mi" == m["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"]["memory"]
                    for s, m in zip(svc, mans))))
    # SIMULADOR: colocacion de pods
    a, p, u = colocar_pods(svc, NODOS_K8S)
    res.append(("SIMULADOR apply: 8 pods Running, 0 Pending", len(a) == 8 and not p))
    res.append(("SIMULADOR apply: memoria 2240/2560/1600", u == {"Rimac": 2240, "Lince": 2560, "SanMiguel": 1600}))
    a, p, u = colocar_pods(svc, ["Rimac", "SanMiguel"])
    res.append(("SIMULADOR cae Lince: 8 Running en 2 nodos (3200/3200)", len(a) == 8 and not p and u == {"Rimac": 3200, "SanMiguel": 3200}))
    esc = escalar(svc, "delifiis-p3", 4)
    res.append(("SIMULADOR scale p3=4: total 8320 MB", sum(s["memoria_mb"] * s["replicas"] for s in esc) == 8320))
    a, p, u = colocar_pods(esc, ["Rimac", "SanMiguel"])
    res.append(("SIMULADOR 2 nodos + scale: 2 Pending (p4-0, p4-1)", p == ["delifiis-p4-0", "delifiis-p4-1"] and len(a) == 8))
    a, p, u = colocar_pods(esc, ["SanMiguel"])
    res.append(("SIMULADOR solo SanMiguel: 5 Running (3520 MB) y 5 Pending", len(a) == 5 and len(p) == 5 and u == {"SanMiguel": 3520}))
    return res


def main() -> int:
    print("=== MODULO 6 - KUBERNETES (SIMULADO) ===")
    ctl = deployment("pedidos", 4, 128, "250m", "nginx:1.27")
    print("\nCONTROL (practica): Deployment pedidos\n" + a_yaml(ctl))
    print("\nComandos (NO VERIFICADO, kubectl no instalado):")
    for c in comandos_kubectl("pedidos", "pedidos.yaml", 6):
        print("  " + c)
    svc = servicios_delifiis()
    print("\nPROPIO: Deployment delifiis-p1 (cuota S12)\n" + a_yaml(manifiestos_delifiis(svc)[0]))
    print("\nColocacion de pods (capacidad %d MB por nodo, supuesto propio):" % CAPACIDAD_NODO_MB)
    for etiqueta, servicios, nodos in (("apply en 3 nodos", svc, NODOS_K8S),
                                       ("cae Lince", svc, ["Rimac", "SanMiguel"]),
                                       ("scale p3=4 en 2 nodos", escalar(svc, "delifiis-p3", 4), ["Rimac", "SanMiguel"]),
                                       ("solo SanMiguel", escalar(svc, "delifiis-p3", 4), ["SanMiguel"])):
        a, p, u = colocar_pods(servicios, nodos)
        print(f"  {etiqueta}: Running={len(a)} Pending={len(p)} MB={u}")
    print("\n" + validar_manifiesto(ctl)[1])
    return imprimir_verificaciones(verificar())


if __name__ == "__main__":
    raise SystemExit(main())