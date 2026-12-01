"""Semana 14 A - Inspeccion de procfs y sysfs, con analisis independiente."""

from __future__ import annotations

import importlib.util
import math
import os
from pathlib import Path


def _comun():
    if __package__:
        from . import caso_comun
    else:
        import caso_comun
    return caso_comun


def parsear_status(texto: str) -> dict[str, str]:
    """Separa clave y valor en el primer ':', conservando texto y unidades."""
    campos = {}
    for linea in texto.splitlines():
        clave, separador, valor = linea.partition(":")
        if separador and clave.strip() and valor.strip():
            campos[clave.strip()] = valor.strip()
    return campos


def parsear_meminfo(texto: str) -> dict[str, tuple[int, str]]:
    """Devuelve {campo: (cantidad, unidad)}. Sin unidad se usa ''."""
    campos = {}
    for clave, valor in parsear_status(texto).items():
        partes = valor.split()
        if len(partes) <= 2 and _es_pid(partes[0]):
            try:
                campos[clave] = (int(partes[0]), partes[1] if len(partes) == 2 else "")
            except ValueError:
                # Python puede limitar el numero de digitos de un entero.
                continue
    return campos


def _es_pid(nombre: str) -> bool:
    return nombre.isascii() and nombre.isdecimal()


def contar_procesos(nombres) -> int:
    """Cuenta nombres decimales ASCII, como los PID de /proc."""
    return sum(_es_pid(nombre) for nombre in nombres)


def _memoria_mb(texto: str) -> float | None:
    total = parsear_meminfo(texto).get("MemTotal")
    if total is None or total[1] != "kB" or total[0] <= 0:
        return None
    try:
        return total[0] / 1024
    except OverflowError:
        return None


def _carga_un_minuto(texto: str) -> float | None:
    partes = texto.split()
    if not partes:
        return None
    try:
        carga = float(partes[0])
    except ValueError:
        return None
    return carga if math.isfinite(carga) and carga >= 0 else None


def _leer(comun, ruta: Path) -> str:
    try:
        return comun.leer_texto(str(ruta)) or ""
    except (OSError, UnicodeError):
        return ""


def _listar(ruta: Path) -> list[str] | None:
    try:
        return os.listdir(ruta)
    except OSError:
        return None


def _leer_interrupciones(raiz_repo: Path, ruta: Path) -> int | None:
    # Cargar por ruta permite ejecutar el script desde cualquier directorio.
    origen = raiz_repo / "modulo4" / "es_explorar_linux.py"
    spec = importlib.util.spec_from_file_location("es_explorar_linux", origen)
    if spec is None or spec.loader is None:
        return None
    modulo = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(modulo)
        return len(modulo.leer_interrupciones(ruta))
    except OSError:
        return None


def inspeccionar() -> dict:
    """Lee interfaces reales en Linux. None identifica una lectura ausente."""
    comun = _comun()
    if not comun.es_linux():
        return {"estado": "OMITIDO", "motivo": "procfs y sysfs requieren Linux"}

    proc = Path("/proc")
    entradas = _listar(proc)
    modulos = _listar(Path("/sys/module"))
    pid = os.getpid()
    tipo = _leer(comun, proc / "sys/kernel/ostype").strip()
    version = _leer(comun, proc / "sys/kernel/osrelease").strip()
    if entradas is None and modulos is None and not (tipo or version):
        return {"estado": "OMITIDO", "motivo": "procfs y sysfs no son accesibles"}

    return {
        "estado": "OK",
        "tipo_kernel": tipo or None,
        "version_kernel": version or None,
        "cpu": os.cpu_count(),
        "memoria_mb": _memoria_mb(_leer(comun, proc / "meminfo")),
        "procesos": contar_procesos(entradas) if entradas is not None else None,
        "carga_1m": _carga_un_minuto(_leer(comun, proc / "loadavg")),
        "modulos": sorted(modulos) if modulos is not None else None,
        "pid": pid,
        "pid_visible": str(pid) in entradas if entradas is not None else None,
        "status_pid": parsear_status(_leer(comun, proc / str(pid) / "status")),
        "interrupciones": _leer_interrupciones(Path(comun.RAIZ_REPO), proc / "interrupts"),
        "cgroups": _leer(comun, proc / "self/cgroup").splitlines() or None,
    }


def _verificar_analisis() -> list[tuple[str, bool]]:
    meminfo = " MemTotal :  8193 kB\nHugePages_Total: 0\nBuffers:\t128 kB\n"
    status = "Name:\tpython\nPid: 123\nPPid: 1\nState: R (running)\nVmRSS: 2048 kB"
    return [
        ("meminfo conserva cantidades, unidades y contadores sin unidad",
         parsear_meminfo(meminfo) == {
             "MemTotal": (8193, "kB"), "HugePages_Total": (0, ""), "Buffers": (128, "kB"),
         }),
        ("MemTotal se divide entre 1024 sin truncar",
         _memoria_mb(meminfo) == 8.0009765625),
        ("meminfo omite campos malformados y admite cero y enteros grandes",
         parsear_meminfo("Bad\nMemTotal: -1 kB\nBad2: 12 kB extra\n"
                         ": 42 kB\nVacio:\nCero: 0\nGrande: 1099511627776 kB")
         == {"Cero": (0, ""), "Grande": (1099511627776, "kB")}),
        ("memoria vacia, cero, negativa o con otra unidad no se convierte",
         all(_memoria_mb(t) is None for t in (
             "", "Buffers: 8 kB", "MemTotal: 0 kB", "MemTotal: -1 kB",
             "MemTotal: 1 MB", "MemTotal: 128",
         ))),
        ("memoria extrema se convierte sin perder el valor esperado",
         _memoria_mb("MemTotal: 1099511627776 kB") == 1073741824.0
         and _memoria_mb(f"MemTotal: {10**400} kB") is None),
        ("solo se cuentan entradas con nombres decimales ASCII",
         contar_procesos(["1", "123", "self", "sys", "", "3.5", " 2", "-1", "\u00b2"]) == 2),
        ("directorio vacio devuelve cero procesos", contar_procesos([]) == 0),
        ("status conserva nombre, PID, PPID, estado y memoria",
         parsear_status(status) == {
             "Name": "python", "Pid": "123", "PPid": "1", "State": "R (running)",
             "VmRSS": "2048 kB",
         }),
        ("status conserva ':' en valores y omite lineas invalidas",
         parsear_status("sin campo\n: ignorar\nEstado: \nName: a:b") == {"Name": "a:b"}),
        ("parsers aceptan texto vacio",
         parsear_status("") == {} and parsear_meminfo("") == {}),
        ("loadavg usa el primer valor y acepta carga cero",
         _carga_un_minuto("3.25 2.00 1.00 1/123 42") == 3.25
         and _carga_un_minuto("0.00 0.10") == 0.0),
        ("loadavg omite texto malformado, negativos e infinitos",
         all(_carga_un_minuto(t) is None for t in ("", "sin dato", "-1", "NaN", "inf"))),
    ]


def _verificar_lecturas(datos: dict) -> list[tuple[str, bool]]:
    if datos["estado"] == "OMITIDO":
        return []
    pruebas = [("Linux: PID propio entero y positivo", type(datos["pid"]) is int and datos["pid"] > 0)]
    for clave, valido in (
        ("tipo_kernel", lambda v: isinstance(v, str) and bool(v)),
        ("version_kernel", lambda v: isinstance(v, str) and bool(v)),
        ("cpu", lambda v: type(v) is int and v > 0),
        ("memoria_mb", lambda v: isinstance(v, float) and math.isfinite(v) and v > 0),
        ("procesos", lambda v: type(v) is int and v >= 1),
        ("carga_1m", lambda v: isinstance(v, float) and math.isfinite(v) and v >= 0),
        ("modulos", lambda v: isinstance(v, list) and all(isinstance(n, str) and n for n in v)),
        ("pid_visible", lambda v: v is True),
        ("interrupciones", lambda v: type(v) is int and v >= 0),
        ("cgroups", lambda v: isinstance(v, list) and all(len(s.split(":", 2)) == 3 for s in v)),
    ):
        valor = datos[clave]
        if valor is not None:
            pruebas.append((f"Linux: {clave} con tipo y rango esperados", valido(valor)))
    if "Pid" in datos["status_pid"]:
        pruebas.append(("Linux: /proc/PID/status identifica al proceso actual",
                        datos["status_pid"]["Pid"] == str(datos["pid"])))
    return pruebas


def verificar() -> list[tuple[str, bool]]:
    return _verificar_analisis() + _verificar_lecturas(inspeccionar())


def _mostrar(etiqueta: str, valor) -> None:
    if valor is None:
        print(f"[OMITIDO] {etiqueta}: dato no disponible")
    else:
        seguro = str(valor).encode("ascii", "backslashreplace").decode("ascii")
        print(f"{etiqueta}: {seguro}")


def main() -> int:
    print("=== SEMANA 14 A - INSPECCION DEL KERNEL LINUX (DeliFIIS) ===")
    datos = inspeccionar()
    if datos["estado"] == "OMITIDO":
        print(f"[OMITIDO] {datos['motivo']}. Se verifican los analizadores con muestras.")
    else:
        _mostrar("Tipo de kernel", datos["tipo_kernel"])
        _mostrar("Version del kernel", datos["version_kernel"])
        _mostrar("CPU logicas informadas por el sistema", datos["cpu"])
        memoria = datos["memoria_mb"]
        _mostrar("Memoria total (MB, kB / 1024)", f"{memoria:.2f}" if memoria is not None else None)
        _mostrar("Procesos visibles en /proc", datos["procesos"])
        _mostrar("Carga de 1 minuto", datos["carga_1m"])
        modulos = datos["modulos"]
        _mostrar("Entradas visibles en /sys/module", len(modulos) if modulos is not None else None)
        if modulos:
            _mostrar("Primeros modulos", ", ".join(modulos[:12]))

        print("\nModulo 1 - Procesos")
        _mostrar("PID actual", datos["pid"])
        _mostrar("PID visible en /proc", {True: "si", False: "no"}.get(datos["pid_visible"]))
        for clave in ("Name", "Pid", "PPid", "State", "VmRSS"):
            if clave in datos["status_pid"]:
                _mostrar(clave, datos["status_pid"][clave])
        print("mostrador.c registra PID de hijos en modulo1/pedidos.json tras waitpid().")
        print("Es normal que esos hijos terminados ya no aparezcan en /proc.")
        _mostrar("\nSemana 9 - Registros visibles en /proc/interrupts", datos["interrupciones"])
        print("\nSemana 12 - /proc/self/cgroup")
        if datos["cgroups"] is None:
            _mostrar("Pertenencia", None)
        else:
            for linea in datos["cgroups"]:
                _mostrar("Pertenencia", linea)
        print("Los cgroups agrupan procesos para controlar y contabilizar recursos.")

    print("\n=== VERIFICACION ===")
    codigo = _comun().imprimir_verificaciones(_verificar_analisis() + _verificar_lecturas(datos))
    print(f"RESULTADO: {'OK' if codigo == 0 else 'FALLO'}")
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
