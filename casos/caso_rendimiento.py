"""Semana 14 - Parte C: rendimiento, crear procesos frente a crear hilos (Linux).

CONTROL: el codigo de la practica (200 procesos con subprocess vs 200 hilos, 3 repeticiones).
PROPIO: compara tres formas (hilo, os.fork, subprocess) con N=100 y 5 repeticiones.
Los tiempos cambian en cada maquina: aqui solo se verifican invariantes (hilos < procesos).
"""

from __future__ import annotations

import os
import statistics
import subprocess
import threading
import time
from typing import Callable

from caso_comun import es_linux, herramienta_disponible, imprimir_verificaciones

N_CONTROL, REP_CONTROL = 200, 3
N_PROPIO, REP_PROPIO = 100, 5

# Referencias del docente (PPT, su equipo de prueba): solo orientativas
REF_PPT = {"procesos_s": 0.235, "hilos_s": 0.016}


def crear_procesos(n: int) -> float:
    """Crea n procesos con subprocess (comando 'true') y devuelve los segundos. Solo Linux."""
    t0 = time.perf_counter()
    for _ in range(n):
        subprocess.run(["true"])
    return time.perf_counter() - t0


def crear_hilos(n: int) -> float:
    t0 = time.perf_counter()
    for _ in range(n):
        h = threading.Thread(target=lambda: None)
        h.start()
        h.join()
    return time.perf_counter() - t0


def crear_fork(n: int) -> float:
    """Crea n procesos con os.fork (como el mostrador de M1). Solo Linux/Unix."""
    t0 = time.perf_counter()
    for _ in range(n):
        pid = os.fork()
        if pid == 0:
            os._exit(0)
        os.waitpid(pid, 0)
    return time.perf_counter() - t0


def medir(funcion: Callable[[int], float], n: int, repeticiones: int) -> list[float]:
    """Ejecuta funcion(n) varias veces y devuelve la lista de tiempos."""
    return [funcion(n) for _ in range(repeticiones)]


def resumen(tiempos: list[float]) -> tuple[float, float]:
    """(media, minimo) de una lista de tiempos."""
    if not tiempos:
        raise ValueError("No hay mediciones")
    return statistics.mean(tiempos), min(tiempos)


def relacion(media_a: float, media_b: float) -> float:
    """Cuantas veces es mayor a que b (media_a / media_b)."""
    if media_b <= 0:
        raise ValueError("La media de b debe ser positiva")
    return media_a / media_b


def puede_medir() -> bool:
    return es_linux() and herramienta_disponible("true") and hasattr(os, "fork")


def medir_control() -> dict:
    proc = medir(crear_procesos, N_CONTROL, REP_CONTROL)
    hilo = medir(crear_hilos, N_CONTROL, REP_CONTROL)
    mp, mh = statistics.mean(proc), statistics.mean(hilo)
    return {"proc": proc, "hilo": hilo, "media_proc": mp, "media_hilo": mh, "relacion": relacion(mp, mh)}


def medir_propio() -> dict:
    h = statistics.mean(medir(crear_hilos, N_PROPIO, REP_PROPIO))
    f = statistics.mean(medir(crear_fork, N_PROPIO, REP_PROPIO))
    s = statistics.mean(medir(crear_procesos, N_PROPIO, REP_PROPIO))
    return {"hilo": h, "fork": f, "subprocess": s}


def verificar() -> list[tuple[str, bool]]:
    res: list[tuple[str, bool]] = []
    # Con tiempos de ejemplo (corre en Windows y Linux)
    media, minimo = resumen([0.2, 0.3, 0.25])
    res.append(("resumen([0.2, 0.3, 0.25]) = (0.25, 0.2)", abs(media - 0.25) < 1e-9 and minimo == 0.2))
    res.append(("relacion(0.235, 0.016) esta entre 14 y 15 (PPT: unas 15 veces)", 14 < relacion(0.235, 0.016) < 15))
    res.append(("medir repite la funcion el numero pedido de veces", len(medir(lambda n: 0.0, 5, 4)) == 4))
    try:
        relacion(1.0, 0.0)
        res.append(("relacion rechaza un divisor cero", False))
    except ValueError:
        res.append(("relacion rechaza un divisor cero", True))
    # Medicion real (solo Linux)
    if not puede_medir():
        print("[OMITIDO] medicion real: requiere Linux (comando 'true' y os.fork)")
        return res
    c = medir_control()
    res.append(("CONTROL: 3 repeticiones por prueba", len(c["proc"]) == REP_CONTROL and len(c["hilo"]) == REP_CONTROL))
    res.append((f"CONTROL: procesos cuestan mas que hilos (relacion {c['relacion']:.1f} > 1)", c["relacion"] > 1))
    p = medir_propio()
    res.append((f"PROPIO: hilos < fork ({p['hilo']:.4f} < {p['fork']:.4f})", p["hilo"] < p["fork"]))
    res.append((f"PROPIO: hilos < subprocess ({p['hilo']:.4f} < {p['subprocess']:.4f})", p["hilo"] < p["subprocess"]))
    return res


def main() -> int:
    print("=== SEMANA 14 - PARTE C: PROCESOS FRENTE A HILOS ===")
    print(f"Referencia del docente (PPT, su equipo): procesos ~ {REF_PPT['procesos_s']} s, hilos ~ {REF_PPT['hilos_s']} s")
    if puede_medir():
        print(f"\nCONTROL (practica): {N_CONTROL} procesos vs {N_CONTROL} hilos, {REP_CONTROL} repeticiones")
        for ejecucion in (1, 2):
            c = medir_control()
            print(f"  Ejecucion {ejecucion}: procesos {[round(x, 3) for x in c['proc']]} media {c['media_proc']:.3f} s | "
                  f"hilos {[round(x, 4) for x in c['hilo']]} media {c['media_hilo']:.4f} s | relacion {c['relacion']:.1f}")
        p = medir_propio()
        print(f"\nPROPIO: N={N_PROPIO}, {REP_PROPIO} repeticiones (media en segundos)")
        for nombre in ("hilo", "fork", "subprocess"):
            print(f"  {nombre:<11}{p[nombre]:.4f}")
        print("\nNota: estos tiempos son de TU maquina y cambian en cada ejecucion (por eso se repite y se promedia).")
    return imprimir_verificaciones(verificar())


if __name__ == "__main__":
    raise SystemExit(main())