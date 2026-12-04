"""Semana 14 - Parte B: llamadas al sistema con strace (Linux).

Analiza la salida de strace (el analisis se prueba con texto de ejemplo, sin Linux) y,
si hay Linux + strace, la compara con una ejecucion real. Gancho con M1: strace sobre
el 'mostrador' en C (fork -> clone, execl -> execve, waitpid -> wait4).
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile

from caso_comun import RAIZ_REPO, RUTA_MOSTRADOR, es_linux, herramienta_disponible, imprimir_verificaciones

# CONTROL (PPT semana 14): cat /proc/sys/kernel/ostype
# El tamano del buffer del read (131072) es ilustrativo; los demas valores son los de la PPT.
EJEMPLO_CAT = '''openat(AT_FDCWD, "/proc/sys/kernel/ostype", O_RDONLY) = 3
read(3, "Linux\\n", 131072) = 6
write(1, "Linux\\n", 6) = 6
'''

# Ejemplo ilustrativo del formato de 'strace -c' (los numeros son inventados para probar el parser)
EJEMPLO_TABLA_C = '''% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 50.00    0.000100          10        10           read
 30.00    0.000060          12         5         1 openat
 20.00    0.000040           8         5           write
------ ----------- ----------- --------- --------- ----------------
100.00    0.000200                    20         1 total
'''

_LINEA = re.compile(r"^(?:\[pid\s+\d+\]\s+|\d+\s+)?([a-z_0-9]+)\((.*)\)\s+=\s+(-?\d+|\?)")


def parsear_strace(texto: str) -> list[dict]:
    """Convierte lineas de strace en [{'nombre', 'args', 'retorno'}]. Ignora lineas que no son llamadas."""
    llamadas = []
    for linea in texto.splitlines():
        m = _LINEA.match(linea.strip())
        if m:
            ret = m.group(3)
            llamadas.append({"nombre": m.group(1), "args": m.group(2),
                             "retorno": int(ret) if ret != "?" else None})
    return llamadas


def resumen_calls(texto: str) -> dict[str, int]:
    """Cuenta llamadas por nombre a partir de lineas de strace."""
    cuenta: dict[str, int] = {}
    for c in parsear_strace(texto):
        cuenta[c["nombre"]] = cuenta.get(c["nombre"], 0) + 1
    return cuenta


def parsear_tabla_c(texto: str) -> dict[str, int]:
    """Lee la tabla de 'strace -c' y devuelve {syscall: calls} (incluye 'total')."""
    calls: dict[str, int] = {}
    for linea in texto.splitlines():
        t = linea.split()
        if len(t) < 4 or not re.match(r"^\d+(\.\d+)?$", t[0]):
            continue  # cabecera, separadores u otras lineas
        nombre = t[-1]
        calls[nombre] = int(t[2]) if nombre == "total" else int(t[3])
    return calls


def ejecutar_strace(argumentos: list[str], cwd: str | None = None) -> str | None:
    """Ejecuta strace con los argumentos dados y devuelve su salida (strace escribe en stderr).

    Devuelve None si no es Linux o si strace no esta instalado.
    """
    if not (es_linux() and herramienta_disponible("strace")):
        return None
    r = subprocess.run(["strace", *argumentos], capture_output=True, text=True, cwd=cwd, timeout=60)
    return r.stderr


def strace_cat() -> str | None:
    """CONTROL real: strace de 'cat /proc/sys/kernel/ostype'."""
    return ejecutar_strace(["-f", "-e", "trace=openat,read,write", "cat", "/proc/sys/kernel/ostype"])


def strace_mostrador() -> str | None:
    """PROPIO (gancho con M1): cuenta clone/execve/wait4 del mostrador en C.

    Requiere haber compilado modulo1/codigo_c/mostrador y preparar_pedido. Devuelve None si falta algo.
    """
    if not (os.path.isfile(RUTA_MOSTRADOR) and os.path.isfile(os.path.join(os.path.dirname(RUTA_MOSTRADOR), "preparar_pedido"))):
        return None
    with tempfile.TemporaryDirectory() as tmp:
        salida_json = os.path.join(tmp, "pedidos_strace.json")  # no toca modulo1/pedidos.json
        return ejecutar_strace(["-f", "-c", "-e", "trace=clone,clone3,execve,wait4", RUTA_MOSTRADOR, salida_json],
                               cwd=os.path.dirname(RUTA_MOSTRADOR))


def verificar() -> list[tuple[str, bool]]:
    res: list[tuple[str, bool]] = []
    # CONTROL con texto de ejemplo (corre en Windows y Linux)
    llamadas = parsear_strace(EJEMPLO_CAT)
    res.append(("CONTROL PPT: se parsean 3 llamadas (openat, read, write)",
                [c["nombre"] for c in llamadas] == ["openat", "read", "write"]))
    res.append(("CONTROL PPT: openat devuelve el descriptor 3", llamadas[0]["retorno"] == 3))
    res.append(("CONTROL PPT: read(3, ...) lee 6 bytes ('Linux\\n')", llamadas[1]["args"].startswith("3,") and llamadas[1]["retorno"] == 6))
    res.append(("CONTROL PPT: write va al descriptor 1 (salida estandar) con 6 bytes",
                llamadas[2]["args"].startswith("1,") and llamadas[2]["retorno"] == 6))
    res.append(("resumen_calls cuenta 1 openat, 1 read, 1 write", resumen_calls(EJEMPLO_CAT) == {"openat": 1, "read": 1, "write": 1}))
    res.append(("parsear_tabla_c lee read=10, openat=5, write=5 y total=20",
                parsear_tabla_c(EJEMPLO_TABLA_C) == {"read": 10, "openat": 5, "write": 5, "total": 20}))
    res.append(("parsear_strace acepta prefijos de -f ([pid N] y N)",
                [c["nombre"] for c in parsear_strace('[pid 12] clone(child_stack=NULL) = 13\n13 execve("/bin/x", ["x"], 0x1) = 0')] == ["clone", "execve"]))
    # REAL (solo Linux con strace)
    texto = strace_cat()
    if texto is None:
        print("[OMITIDO] strace real: no es Linux o strace no esta instalado (sudo apt install strace)")
    else:
        ll = parsear_strace(texto)
        aperturas = [c for c in ll if c["nombre"] == "openat" and "ostype" in c["args"]]
        escrituras = [c for c in ll if c["nombre"] == "write" and c["args"].startswith("1,")]
        res.append(("REAL cat: openat de ostype devuelve un descriptor >= 3", bool(aperturas) and aperturas[0]["retorno"] >= 3))
        res.append(("REAL cat: write a la salida estandar de 6 bytes", any(e["retorno"] == 6 for e in escrituras)))
    tabla = strace_mostrador()
    if tabla is None:
        print("[OMITIDO] mostrador: falta compilar modulo1/codigo_c (gcc) o strace")
    else:
        t = parsear_tabla_c(tabla)
        clones = t.get("clone", 0) + t.get("clone3", 0)
        res.append((f"PROPIO M1: fork() aparece como clone/clone3 (>= 4); obtenido {clones}", clones >= 4))
        res.append((f"PROPIO M1: execl() aparece como execve (>= 5); obtenido {t.get('execve', 0)}", t.get("execve", 0) >= 5))
        res.append((f"PROPIO M1: waitpid() aparece como wait4 (>= 4); obtenido {t.get('wait4', 0)}", t.get("wait4", 0) >= 4))
    return res


def main() -> int:
    print("=== SEMANA 14 - PARTE B: LLAMADAS AL SISTEMA ===")
    print("\nCONTROL (texto de ejemplo con los valores de la PPT):")
    for c in parsear_strace(EJEMPLO_CAT):
        print(f"  {c['nombre']}({c['args']}) = {c['retorno']}")
    texto = strace_cat()
    if texto:
        print("\nREAL: strace de cat (total de llamadas por nombre):", resumen_calls(texto))
    tabla = strace_mostrador()
    if tabla:
        print("\nPROPIO M1: strace -c del mostrador:\n" + tabla)
    return imprimir_verificaciones(verificar())


if __name__ == "__main__":
    raise SystemExit(main())