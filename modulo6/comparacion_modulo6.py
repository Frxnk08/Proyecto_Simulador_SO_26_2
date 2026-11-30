from __future__ import annotations

import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

MODULOS_DIST = [
    ("Rol 1 - Comunicacion y Canal", "dist_comunicacion"),
    ("Rol 1 - RPC Real (XML-RPC)", "dist_rpc"),
    ("Rol 2 - Latidos y Tolerancia", "dist_latidos"),
    ("Rol 2 - MapReduce Distribuido", "dist_mapreduce"),
    ("Rol 3 - Quorum y Replicacion", "dist_quorum"),
    ("Rol 3 - Orquestacion Kubernetes", "dist_kubernetes"),
    ("Rol 4 - Integracion Distribuida", "dist_integracion"),
]


def main() -> int:
    total_verif = 0
    verif_ok = 0
    modulos_ok = 0
    modulos_pendientes = []
    modulos_con_fallo = []

    print("=========================================================")
    print("  MODULO 6: VERIFICACION INTEGRADA SISTEMAS DISTRIBUIDOS")
    print("=========================================================\n")

    for etiqueta, nombre_mod in MODULOS_DIST:
        try:
            mod = importlib.import_module(nombre_mod)
            if not hasattr(mod, "verificar"):
                print(f"[PENDIENTE] {etiqueta} ({nombre_mod}.py): sin funcion verificar()\n")
                modulos_pendientes.append(nombre_mod)
                continue

            resultados = mod.verificar()
            todo_bien_mod = True
            print(f">>> {etiqueta} ({nombre_mod}.py):")
            for desc, cumple in resultados:
                total_verif += 1
                if cumple:
                    verif_ok += 1
                    print(f"  [OK] {desc}")
                else:
                    todo_bien_mod = False
                    print(f"  [FALLO] {desc}")

            if todo_bien_mod and len(resultados) > 0:
                modulos_ok += 1
            else:
                modulos_con_fallo.append(nombre_mod)
            print()

        except ImportError:
            print(f"[PENDIENTE] {etiqueta} ({nombre_mod}.py): aun no disponible\n")
            modulos_pendientes.append(nombre_mod)
        except Exception as exc:
            print(f"[FALLO] {etiqueta} ({nombre_mod}.py): error al importar/ejecutar ({exc})\n")
            modulos_con_fallo.append(nombre_mod)

    total_modulos = len(MODULOS_DIST)
    print("=========================================================")
    print(f"Verificaciones: {verif_ok}/{total_verif}")
    print(f"Modulos: {modulos_ok}/{total_modulos}")
    print("=========================================================")

    if modulos_con_fallo:
        print("RESULTADO: FALLO")
        return 1
    if modulos_pendientes:
        print("RESULTADO: PARCIAL")
        return 0

    print("RESULTADO: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())