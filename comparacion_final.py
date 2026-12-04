"""Integrador final del proyecto SO-Sim (Caso DeliFIIS).

Ejecuta los comparadores de M3, M4, M5 (seguridad y virtualizacion), M6 y casos/.
M1 y M2 se muestran como verificacion manual (ejecucion directa de sus scripts).
"""
from __future__ import annotations

import importlib
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))

COMPARADORES = [
    ("Modulo 3 (Reemplazo)", os.path.join(RAIZ, "modulo3", "comparacion_reemplazo.py")),
    ("Modulo 4 (E/S y Archivos)", os.path.join(RAIZ, "modulo4", "comparacion_modulo4.py")),
    ("Modulo 5 (Seguridad)", os.path.join(RAIZ, "modulo5", "comparacion_modulo5.py")),
    ("Modulo 5 (Virtualizacion)", os.path.join(RAIZ, "modulo5", "comparacion_virtualizacion.py")),
    ("Modulo 6 (Distribuidos)", os.path.join(RAIZ, "modulo6", "comparacion_modulo6.py")),
]

CASOS = [
    ("Caso A - Kernel (/proc)", "caso_kernel"),
    ("Caso B - Syscalls (strace)", "caso_syscalls"),
    ("Caso C - Procesos vs Hilos", "caso_rendimiento"),
    ("Caso D - Comparacion SO", "caso_comparacion"),
    ("Caso E - Matriz ponderada", "caso_matriz"),
]


def _extraer_conteos(salida: str) -> tuple[int, int]:
    """Extrae el resumen X/Y de la salida de un comparador."""
    # En comparacion_virtualizacion hay 'Verificaciones internas' y 'Verificaciones de modulos'
    internas = re.search(r"Verificaciones internas[^:]*:\s*(\d+)/(\d+)", salida)
    modulos = re.search(r"Verificaciones de modulos[^:]*:\s*(\d+)/(\d+)", salida)
    if internas and modulos:
        ok = int(internas.group(1)) + int(modulos.group(1))
        tot = int(internas.group(2)) + int(modulos.group(2))
        return ok, tot

    coincidencias = re.findall(r"(\d+)\s*/\s*(\d+)\s*verificaciones|Verificaciones[^:]*:\s*(\d+)\s*/\s*(\d+)", salida, re.IGNORECASE)
    if coincidencias:
        a, b, c, d = coincidencias[-1]
        if a and b:
            return int(a), int(b)
        return int(c), int(d)
    return 0, 0


def _ejecutar_comparador(nombre: str, ruta: str) -> tuple[str, int, int, str]:
    """Ejecuta un script comparador y devuelve (nombre, ok, total, estado)."""
    if not os.path.exists(ruta):
        return (nombre, 0, 0, "PENDIENTE")
    proc = subprocess.run([sys.executable, ruta], capture_output=True, text=True, cwd=RAIZ)
    salida = (proc.stdout or "") + "\n" + (proc.stderr or "")
    ok, total = _extraer_conteos(salida)
    if proc.returncode != 0 or "RESULTADO: FALLO" in salida:
        estado = "FALLO"
    elif "RESULTADO: PARCIAL" in salida:
        estado = "PARCIAL"
    else:
        estado = "OK"
    return (nombre, ok, total, estado)


def _ejecutar_casos() -> tuple[int, int, str, list[tuple[str, int, int, str]]]:
    """Ejecuta verificar() de los archivos disponibles en casos/."""
    ruta_casos = os.path.join(RAIZ, "casos")
    if ruta_casos not in sys.path:
        sys.path.insert(0, ruta_casos)

    detalle: list[tuple[str, int, int, str]] = []
    ok_casos, tot_casos = 0, 0
    hay_pendiente, hay_fallo = False, False

    for etiqueta, mod_name in CASOS:
        try:
            mod = importlib.import_module(mod_name)
            if not hasattr(mod, "verificar"):
                detalle.append((etiqueta, 0, 0, "PENDIENTE"))
                hay_pendiente = True
                continue
            res = mod.verificar()
            c_ok = sum(1 for _, cumple in res if cumple)
            c_tot = len(res)
            ok_casos += c_ok
            tot_casos += c_tot
            est = "OK" if c_ok == c_tot and c_tot > 0 else "FALLO"
            if est == "FALLO":
                hay_fallo = True
            detalle.append((etiqueta, c_ok, c_tot, est))
        except ImportError:
            detalle.append((etiqueta, 0, 0, "PENDIENTE"))
            hay_pendiente = True
        except Exception:
            detalle.append((etiqueta, 0, 0, "FALLO"))
            hay_fallo = True

    estado_casos = "FALLO" if hay_fallo else ("PARCIAL" if hay_pendiente else "OK")
    return ok_casos, tot_casos, estado_casos, detalle


def main() -> int:
    print("====================================================================")
    print("  SO-SIM DELIFIIS · VERIFICACION FINAL INTEGRADORA (M1 - M6 + CASOS)")
    print("====================================================================\n")

    filas: list[tuple[str, str, str]] = [
        ("Modulo 1 (Planificacion)", "verificacion manual", "MANUAL (simulador_planificacion.py --verificar)"),
        ("Modulo 2 (Sincronizacion)", "verificacion manual", "MANUAL (productor_consumidor / filosofos)"),
    ]

    total_ok, total_verif = 0, 0
    hay_fallo, hay_parcial = False, False

    for nombre, ruta in COMPARADORES:
        _, ok, tot, est = _ejecutar_comparador(nombre, ruta)
        total_ok += ok
        total_verif += tot
        if est == "FALLO":
            hay_fallo = True
        elif est in ("PARCIAL", "PENDIENTE"):
            hay_parcial = True
        filas.append((nombre, f"{ok}/{tot}" if tot else "0/0", est))

    c_ok, c_tot, c_est, c_det = _ejecutar_casos()
    total_ok += c_ok
    total_verif += c_tot
    if c_est == "FALLO":
        hay_fallo = True
    elif c_est == "PARCIAL":
        hay_parcial = True
    filas.append(("Semana 14 (casos/)", f"{c_ok}/{c_tot}" if c_tot else "0/0", c_est))

    print(f"{'Modulo':<30} | {'Verificaciones':<20} | {'Estado'}")
    print("-" * 72)
    for mod, verif, est in filas:
        print(f"{mod:<30} | {verif:<20} | {est}")

    print("\nDetalle carpeta casos/:")
    for etq, ok, tot, est in c_det:
        print(f"  - {etq:<28} -> {ok}/{tot} [{est}]")

    print("\n====================================================================")
    print(f"Total verificaciones automatizadas: {total_ok}/{total_verif}")
    if hay_fallo:
        print("RESULTADO: FALLO")
        return 1
    if hay_parcial:
        print("RESULTADO: PARCIAL")
        return 0
    print("RESULTADO: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
