"""Semana 14 D - Comparacion documentada de Linux, Windows y macOS."""

from __future__ import annotations

from textwrap import wrap
from typing import NamedTuple
from urllib.parse import urlsplit


class Dato(NamedTuple):
    texto: str
    fuentes: tuple[str, ...]


PENDIENTE = Dato("por completar con fuente oficial", ())
FUENTES = {
    "L1": ("Linux Kernel Documentation: modulos", "https://docs.kernel.org/kbuild/modules.html"),
    "L2": ("Linux Kernel Documentation: licencia GPLv2", "https://docs.kernel.org/process/license-rules.html"),
    "L3": ("Linux Kernel Documentation: sistemas de archivos", "https://docs.kernel.org/filesystems/index.html"),
    "L4": ("systemd: archivos de configuracion sysctl.d", "https://www.freedesktop.org/software/systemd/man/latest/sysctl.d.html"),
    "L5": ("GNU: Bash", "https://www.gnu.org/software/bash/manual/"),
    "L6": ("GNU: Coreutils", "https://www.gnu.org/software/coreutils/manual/coreutils.html"),
    "L7": ("Linux Kernel Documentation: arquitecturas CPU", "https://docs.kernel.org/arch/index.html"),
    "L8": ("Linux Kernel Documentation: procfs", "https://docs.kernel.org/filesystems/proc.html"),
    "L9": ("Linux Kernel Documentation: planificacion", "https://docs.kernel.org/scheduler/index.html"),
    "L10": ("Linux Kernel Documentation: memoria", "https://docs.kernel.org/admin-guide/mm/index.html"),
    "L11": ("Linux Kernel Documentation: VFS", "https://docs.kernel.org/filesystems/vfs.html"),
    "L12": ("Linux man-pages: bits de modo", "https://www.man7.org/linux/man-pages/man2/chmod.2.html"),
    "L13": ("Linux man-pages: namespaces", "https://man7.org/linux/man-pages/man7/namespaces.7.html"),
    "L14": ("Linux Kernel Documentation: cgroups v2", "https://docs.kernel.org/admin-guide/cgroup-v2.html"),
    "L15": ("Linux Kernel Documentation: TCP/IP", "https://docs.kernel.org/networking/ip-sysctl.html"),
    "L16": ("Kernel.org: Linux Kernel 2.4 Internals, arquitectura",
            "https://www.kernel.org/doc/mirror/lki.pdf#page=34"),
    "W1": ("Microsoft Learn: Kernel y Ejecutivo",
           "https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/k"),
    "W2": ("Microsoft: licencia Windows 11 OEM",
           "https://www.microsoft.com/content/dam/microsoft/usetm/documents/windows/11/oem-%28pre-installed%29/UseTerms_OEM_Windows_11_English.pdf"),
    "W3": ("Microsoft Learn: NTFS", "https://learn.microsoft.com/en-us/windows-server/storage/file-server/ntfs-overview"),
    "W4": ("Microsoft Learn: Registro", "https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry"),
    "W5": ("Microsoft Learn: directivas de grupo",
           "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"),
    "W6": ("Microsoft Learn: PowerShell", "https://learn.microsoft.com/en-us/powershell/scripting/overview"),
    "W7": ("Microsoft Learn: procesadores compatibles",
           "https://learn.microsoft.com/en-us/windows-hardware/design/minimum/windows-processor-requirements"),
    "W8": ("Microsoft Learn: listas de control de acceso",
           "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-lists"),
    "W9": ("Microsoft Learn: Active Directory Domain Services",
           "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-domain-services"),
    "A1": ("Apple Open Source: XNU", "https://github.com/apple-oss-distributions/xnu"),
    "A2": ("Apple: licencia macOS Tahoe", "https://www.apple.com/legal/sla/docs/macOSTahoe.pdf"),
    "A3": ("Apple Support: APFS", "https://support.apple.com/guide/disk-utility/file-system-formats-dsku19ed921c/22.7/mac/27"),
    "A4": ("Apple Developer: preferencias y property lists",
           "https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/UserDefaults/index.html"),
    "A5": ("Apple Support: zsh en Terminal", "https://support.apple.com/en-sa/guide/terminal/trml113/mac"),
    "A6": ("Apple Support: Atajos en Mac", "https://support.apple.com/guide/shortcuts-mac/welcome-apd562f48430/mac"),
    "A7": ("Apple Support: modelos Mac compatibles", "https://support.apple.com/en-us/122867"),
    "A8": ("Apple Developer: Mach",
           "https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/KernelProgramming/Mach/Mach.html"),
    "A9": ("Apple Developer: BSD",
           "https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/KernelProgramming/BSD/BSD.html"),
    "A10": ("Apple Developer: arquitectura del kernel e I/O Kit",
            "https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/KernelProgramming/Architecture/Architecture.html"),
    "A11": ("Apple Support: Secure Enclave", "https://support.apple.com/en-al/guide/security/sec59b0b31ff/web"),
    "A12": ("Apple Support: seguridad de hardware", "https://support.apple.com/en-lamr/guide/security/secf020d1074/web"),
}

# Los criterios y sus etiquetas vienen del reparto. Las referencias documentan
# las caracteristicas subyacentes, p. ej., Kernel y Ejecutivo en Windows NT.
TABLA_COMPARATIVA = {
    "Tipo de kernel": {
        "Linux": Dato("Monolitico modular", ("L16", "L1")),
        "Windows": Dato("Hibrido, Windows NT", ("W1",)),
        "macOS": Dato("Hibrido, XNU (Mach + BSD)", ("A1",)),
    },
    "Licencia": {
        "Linux": Dato("Codigo abierto, GPLv2 (kernel)", ("L2",)),
        "Windows": Dato("Propietario", ("W2",)),
        "macOS": Dato("Propietario, Darwin parcialmente abierto", ("A2", "A1")),
    },
    "Sistema de archivos": {
        "Linux": Dato("ext4, XFS, Btrfs", ("L3",)),
        "Windows": Dato("NTFS", ("W3",)),
        "macOS": Dato("APFS", ("A3",)),
    },
    "Configuracion": {
        "Linux": Dato("Archivos de texto", ("L4", "L8")),
        "Windows": Dato("Registro y politicas", ("W4", "W5")),
        "macOS": Dato(".plist y preferencias", ("A4",)),
    },
    "Automatizacion": {
        "Linux": Dato("Bash y utilidades Unix", ("L5", "L6")),
        "Windows": Dato("PowerShell", ("W6",)),
        "macOS": Dato("Terminal, zsh y atajos", ("A5", "A6")),
    },
    "Hardware": {
        "Linux": Dato("Amplia compatibilidad", ("L7",)),
        "Windows": Dato("Amplia compatibilidad", ("W7",)),
        "macOS": Dato("Equipos Apple", ("A7", "A2")),
    },
}

RASGOS_DISTINTIVOS = {
    "Linux": Dato(
        "/proc expone el estado del kernel y sus procesos para diagnostico. "
        "Los modulos cargables permiten incorporar controladores sin recompilar el kernel.",
        ("L8", "L1"),
    ),
    "Windows": Dato(
        "El Registro organiza configuracion del sistema y aplicaciones por claves. "
        "Ofrece una interfaz comun para consultar y gestionar esos ajustes.",
        ("W4",),
    ),
    "macOS": Dato(
        "La integracion de macOS con el hardware Apple permite proteger claves "
        "mediante Secure Enclave, un subsistema aislado del procesador principal.",
        ("A12", "A11"),
    ),
}

# Las relaciones con SO-Sim son analogias del equipo. Las fuentes describen
# los subsistemas reales, no la implementacion de este repositorio.
MAPA_SUBSISTEMAS = {
    "Modulo 1 - Procesos y planificacion": {
        "Linux": Dato("Planificador y gestion de procesos", ("L9", "L8")),
        "Windows": Dato("Kernel: planificacion e interrupciones. Ejecutivo: procesos", ("W1",)),
        "macOS": Dato("Mach: tareas e hilos. BSD: procesos", ("A8", "A9")),
    },
    "Modulo 2 - Sincronizacion": {
        "Linux": PENDIENTE, "Windows": PENDIENTE, "macOS": PENDIENTE,
    },
    "Modulo 3 - Memoria": {
        "Linux": Dato("Gestion de memoria", ("L10",)),
        "Windows": Dato("Ejecutivo: administracion de memoria", ("W1",)),
        "macOS": Dato("Mach: memoria virtual", ("A8",)),
    },
    "Modulo 4 - Archivos y entrada/salida": {
        "Linux": Dato("VFS", ("L11",)),
        "Windows": Dato("Ejecutivo: E/S. Sistema de archivos: NTFS", ("W1", "W3")),
        "macOS": Dato("BSD e I/O Kit", ("A9", "A10")),
    },
    "Modulo 5 - Seguridad": {
        "Linux": Dato("Permisos rwx", ("L12",)),
        "Windows": Dato("ACL y Active Directory", ("W8", "W9")),
        "macOS": Dato("Permisos Unix y Secure Enclave", ("A9", "A11")),
    },
    "Semana 12 - Virtualizacion": {
        "Linux": Dato("Namespaces y cgroups", ("L13", "L14")),
        "Windows": PENDIENTE, "macOS": PENDIENTE,
    },
    "Modulo 6 - Sistemas distribuidos": {
        "Linux": Dato("Pila TCP/IP", ("L15",)),
        "Windows": PENDIENTE, "macOS": PENDIENTE,
    },
}


def _comun():
    if __package__:
        from . import caso_comun
    else:
        import caso_comun
    return caso_comun


def _dato_valido(dato: Dato) -> bool:
    if not isinstance(dato, Dato) or not isinstance(dato.texto, str) or not isinstance(dato.fuentes, tuple):
        return False
    if dato == PENDIENTE:
        return True
    return (bool(dato.texto.strip())
            and dato.texto != PENDIENTE.texto and bool(dato.fuentes)
            and all(isinstance(ref, str) and ref in FUENTES for ref in dato.fuentes))


def _url_valida(url: str) -> bool:
    try:
        partes = urlsplit(url)
    except ValueError:
        return False
    return partes.scheme == "https" and bool(partes.hostname) and not any(c.isspace() for c in url)


def verificar() -> list[tuple[str, bool]]:
    sistemas = tuple(_comun().SISTEMAS)
    criterios = {
        "Tipo de kernel", "Licencia", "Sistema de archivos",
        "Configuracion", "Automatizacion", "Hardware",
    }
    modulos = {
        "Modulo 1 - Procesos y planificacion", "Modulo 2 - Sincronizacion",
        "Modulo 3 - Memoria", "Modulo 4 - Archivos y entrada/salida",
        "Modulo 5 - Seguridad", "Semana 12 - Virtualizacion", "Modulo 6 - Sistemas distribuidos",
    }
    return [
        ("contrato comun: exactamente Linux, Windows y macOS",
         len(sistemas) == 3 and set(sistemas) == {"Linux", "Windows", "macOS"}),
        ("tabla: exactamente los seis criterios del reparto", set(TABLA_COMPARATIVA) == criterios),
        ("tabla: cada criterio incluye los tres sistemas",
         all(set(fila) == set(sistemas) for fila in TABLA_COMPARATIVA.values())),
        ("tabla: cada fila tiene al menos una referencia oficial registrada",
         all(any(_dato_valido(dato) and dato.fuentes for dato in fila.values())
             for fila in TABLA_COMPARATIVA.values())),
        ("tabla: cada celda tiene contenido y referencias o marcador explicito",
         all(_dato_valido(dato) for fila in TABLA_COMPARATIVA.values() for dato in fila.values())),
        ("rasgos: los tres sistemas tienen explicacion respaldada",
         set(RASGOS_DISTINTIVOS) == set(sistemas)
         and all(dato != PENDIENTE and _dato_valido(dato) for dato in RASGOS_DISTINTIVOS.values())),
        ("mapa: filas exactas del reparto", set(MAPA_SUBSISTEMAS) == modulos),
        ("mapa: solo utiliza los sistemas del contrato",
         all(set(fila) == set(sistemas) for fila in MAPA_SUBSISTEMAS.values())),
        ("mapa: relaciones con fuente o marcador explicito",
         all(_dato_valido(dato) for fila in MAPA_SUBSISTEMAS.values() for dato in fila.values())),
        ("mapa: sincronizacion y sistemas fuera del alcance se marcan pendientes",
         all(dato == PENDIENTE for dato in MAPA_SUBSISTEMAS["Modulo 2 - Sincronizacion"].values())
         and all(MAPA_SUBSISTEMAS[fila][s] == PENDIENTE
                 for fila in ("Semana 12 - Virtualizacion", "Modulo 6 - Sistemas distribuidos")
                 for s in ("Windows", "macOS"))),
        ("fuentes: titulos y enlaces HTTPS con formato valido",
         bool(FUENTES) and all(titulo.strip() and _url_valida(url)
                              for titulo, url in FUENTES.values())),
        ("validadores rechazan datos vacios, referencias desconocidas y enlaces invalidos",
         all(not _dato_valido(dato) for dato in (
             Dato(" ", ("L1",)), Dato("sin fuente", ()), Dato("invalida", ("no existe",)),
         )) and all(not _url_valida(url) for url in ("", "https://", "ftp://ejemplo.org"))),
    ]


def _con_referencias(dato: Dato) -> str:
    return f"{dato.texto} [{', '.join(dato.fuentes)}]" if dato.fuentes else dato.texto


def _imprimir_tabla(titulo: str, filas: dict, sistemas: tuple[str, ...]) -> None:
    anchos = (22, 23, 23, 24)
    print(f"\n{titulo}")
    print(" | ".join(t.ljust(a) for t, a in zip(("Criterio", *sistemas), anchos)))
    print("-+-".join("-" * a for a in anchos))
    for nombre, fila in filas.items():
        celdas = (nombre, *(_con_referencias(fila[s]) for s in sistemas))
        columnas = [wrap(celda, width=ancho) for celda, ancho in zip(celdas, anchos)]
        for i in range(max(map(len, columnas))):
            print(" | ".join((col[i] if i < len(col) else "").ljust(a)
                             for col, a in zip(columnas, anchos)).rstrip())
        print("-+-".join("-" * a for a in anchos))


def main() -> int:
    comun = _comun()
    sistemas = tuple(comun.SISTEMAS)
    print("=== SEMANA 14 D - COMPARACION DE SISTEMAS OPERATIVOS (DeliFIIS) ===")
    print("Reparto/PPT: criterios y etiquetas de la tabla. Las claves citan las fuentes.")
    print("Windows NT: 'hibrido' es la etiqueta del reparto. Microsoft describe Kernel y Ejecutivo.")
    print("Alcance: ejemplos de configuracion y familias de hardware documentadas.")
    _imprimir_tabla("Tabla comparativa", TABLA_COMPARATIVA, sistemas)

    print("\nRasgos distintivos respaldados por documentacion")
    for sistema in sistemas:
        print(f"{sistema}: {_con_referencias(RASGOS_DISTINTIVOS[sistema])}")
    _imprimir_tabla("Mapa de SO-Sim a subsistemas reales (analogias del equipo)", MAPA_SUBSISTEMAS, sistemas)

    print("\nFuentes primarias consultadas (verificacion de estructura sin red)")
    for clave, (titulo, url) in FUENTES.items():
        print(f"[{clave}] {titulo}: {url}")
    print("\n=== VERIFICACION ===")
    codigo = comun.imprimir_verificaciones(verificar())
    print(f"RESULTADO: {'OK' if codigo == 0 else 'FALLO'}")
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
