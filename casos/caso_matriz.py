from __future__ import annotations

from caso_comun import SISTEMAS, imprimir_verificaciones

TOLERANCIA_FLOAT = 1e-6

CONTROL = {
    "criterios": (
        "Rendimiento en servidor",
        "Seguridad",
        "Costo",
        "Compatibilidad",
        "Facilidad",
    ),
    "notas": {
        "Linux": [5, 4, 5, 3, 3],
        "Windows": [3, 3, 3, 5, 4],
        "macOS": [3, 4, 2, 3, 5],
    },
    "puestos": {
        "Servidor de pedidos": [0.25, 0.25, 0.20, 0.15, 0.15],
        "Caja y administracion": [0.10, 0.15, 0.15, 0.35, 0.25],
        "Caja (cambio costo)": [0.10, 0.15, 0.35, 0.15, 0.25],
    },
    "esperados": {
        "Servidor de pedidos": ("Linux", {"Linux": 4.15, "Windows": 3.45, "macOS": 3.35}),
        "Caja y administracion": ("Windows", {"Linux": 3.65, "Windows": 3.95, "macOS": 3.50}),
        "Caja (cambio costo)": ("Linux", {"Linux": 4.05, "Windows": 3.55, "macOS": 3.30}),
    },
}

PROPIOS = {
    "criterios": (
        "Rendimiento en servidor",
        "Seguridad",
        "Costo",
        "Compatibilidad",
        "Facilidad",
        "Contenedores (S12)",
        "Herramientas creativas",
    ),
    "notas": {
        "Linux": [5, 4, 5, 3, 3, 5, 2],
        "Windows": [3, 3, 3, 5, 4, 3, 4],
        "macOS": [3, 4, 2, 3, 5, 3, 5],
    },
    "puestos": {
        "Nodo de servicios DeliFIIS": [0.20, 0.20, 0.15, 0.10, 0.10, 0.25, 0.00],
        "Caja y administracion": [0.05, 0.15, 0.15, 0.30, 0.25, 0.05, 0.05],
        "Diseno y marketing": [0.00, 0.10, 0.10, 0.20, 0.20, 0.00, 0.40],
        "Diseno (mayor compatibilidad)": [0.00, 0.10, 0.10, 0.40, 0.20, 0.00, 0.20],
    },
    "esperados": {
        "Nodo de servicios DeliFIIS": ("Linux", {"Linux": 4.40, "Windows": 3.30, "macOS": 3.25}),
        "Caja y administracion": ("Windows", {"Linux": 3.60, "Windows": 3.90, "macOS": 3.60}),
        "Diseno y marketing": ("macOS", {"Linux": 2.90, "Windows": 4.00, "macOS": 4.20}),
        "Diseno (mayor compatibilidad)": ("Windows", {"Linux": 3.10, "Windows": 4.20, "macOS": 3.80}),
    },
}


def validar_pesos(pesos: list[float] | tuple[float, ...]) -> None:
    """Valida que los pesos sean no negativos y sumen exactamente 1.0."""
    if not pesos:
        raise ValueError("La lista de pesos no puede estar vacia")
    if any(p < 0 for p in pesos):
        raise ValueError("Los pesos no pueden ser negativos")
    suma = sum(pesos)
    if abs(suma - 1.0) > TOLERANCIA_FLOAT:
        raise ValueError(f"Los pesos deben sumar 1.0 (suma actual: {suma:.6f})")


def puntaje(pesos: list[float] | tuple[float, ...], notas: list[float] | tuple[float, ...]) -> float:
    """Calcula el puntaje ponderado redondeado a 2 decimales."""
    validar_pesos(pesos)
    if len(pesos) != len(notas):
        raise ValueError("La cantidad de pesos debe coincidir con la cantidad de notas")
    total = sum(p * n for p, n in zip(pesos, notas))
    return round(total, 2)


def recomendar(
    puesto: str,
    notas: dict[str, list[float] | tuple[float, ...]] | None = None,
    pesos_por_puesto: dict[str, list[float] | tuple[float, ...]] | None = None,
) -> tuple[str, dict[str, float]]:
    """Evalua los sistemas para un puesto y devuelve (ganador, {sistema: puntaje}).

    Regla de desempate: si dos sistemas empatan al redondear a 2 decimales,
    gana el que tenga mayor nota en el criterio de mayor peso.
    """
    if notas is None:
        notas = PROPIOS["notas"]
    if pesos_por_puesto is None:
        pesos_por_puesto = PROPIOS["puestos"]

    if puesto not in pesos_por_puesto:
        raise ValueError(f"Puesto desconocido: {puesto}")

    pesos = pesos_por_puesto[puesto]
    validar_pesos(pesos)

    puntajes: dict[str, float] = {}
    for so in SISTEMAS:
        if so not in notas:
            raise ValueError(f"Faltan notas para el sistema: {so}")
        puntajes[so] = puntaje(pesos, notas[so])

    idx_criterio_principal = max(range(len(pesos)), key=lambda i: pesos[i])

    def _clave_orden(so: str) -> tuple[float, float, int]:
        
        return (
            puntajes[so],
            float(notas[so][idx_criterio_principal]),
            -SISTEMAS.index(so),
        )

    ganador = max(SISTEMAS, key=_clave_orden)
    return ganador, puntajes


def _comparar_puntajes(obtenido: dict[str, float], esperado: dict[str, float]) -> bool:
    if set(obtenido.keys()) != set(esperado.keys()):
        return False
    return all(abs(obtenido[k] - esperado[k]) < TOLERANCIA_FLOAT for k in esperado)


def verificar() -> list[tuple[str, bool]]:
    """Verifica validacion de pesos, casos CONTROL y casos PROPIO."""
    pruebas: list[tuple[str, bool]] = []

    error_suma = False
    try:
        validar_pesos([0.5, 0.4])
    except ValueError:
        error_suma = True
    pruebas.append((
        "Validacion: validar_pesos rechaza pesos que no suman 1.0",
        error_suma,
    ))

    ctrl_ok = True
    for puesto, (gan_esp, pts_esp) in CONTROL["esperados"].items():
        gan_obt, pts_obt = recomendar(puesto, CONTROL["notas"], CONTROL["puestos"])
        if gan_obt != gan_esp or not _comparar_puntajes(pts_obt, pts_esp):
            ctrl_ok = False
            break
    pruebas.append((
        "CONTROL: Servidor (Linux 4.15), Caja (Windows 3.95) y cambio costo (Linux 4.05)",
        ctrl_ok,
    ))

    propio_ok = True
    for puesto, (gan_esp, pts_esp) in PROPIOS["esperados"].items():
        gan_obt, pts_obt = recomendar(puesto, PROPIOS["notas"], PROPIOS["puestos"])
        if gan_obt != gan_esp or not _comparar_puntajes(pts_obt, pts_esp):
            propio_ok = False
            break
    pruebas.append((
        "PROPIO (7 criterios): Nodo (Linux 4.40), Caja (Windows 3.90) y Diseno (macOS 4.20 -> Windows 4.20)",
        propio_ok,
    ))

    notas_empate = {"Linux": [4, 5], "Windows": [5, 4], "macOS": [4, 5]}
    pesos_empate = {"Prueba empate": [0.50, 0.50]}
    gan_emp, pts_emp = recomendar("Prueba empate", notas_empate, pesos_empate)
    empate_real = (
        abs(pts_emp["Linux"] - 4.50) < TOLERANCIA_FLOAT
        and abs(pts_emp["Windows"] - 4.50) < TOLERANCIA_FLOAT
        and abs(pts_emp["macOS"] - 4.50) < TOLERANCIA_FLOAT
    )
    notas_empate_inv = {"Linux": [5, 4], "Windows": [4, 5], "macOS": [4, 5]}
    gan_inv, pts_inv = recomendar("Prueba empate", notas_empate_inv, pesos_empate)
    pruebas.append((
        "Desempate: igualdad real (4.50) resuelta por criterio principal y orden de prioridad",
        empate_real and gan_emp == "Windows"
        and abs(pts_inv["Linux"] - 4.50) < TOLERANCIA_FLOAT and gan_inv == "Linux",
    ))

    notas_criterio2 = {"Linux": [5, 4, 5], "Windows": [4, 5, 4], "macOS": [5, 4, 5]}
    pesos_criterio2 = {"Empate criterio 2": [0.20, 0.50, 0.30]}
    gan_c2, pts_c2 = recomendar("Empate criterio 2", notas_criterio2, pesos_criterio2)
    pruebas.append((
        "Desempate: con mayor peso en criterio no inicial (0.50 en idx 1), gana Windows (4.50)",
        all(abs(pts_c2[s] - 4.50) < TOLERANCIA_FLOAT for s in SISTEMAS) and gan_c2 == "Windows",
    ))

    return pruebas


def main() -> int:
    print("=== SEMANA 14 (PARTE E) - MATRIZ PONDERADA DE SISTEMAS OPERATIVOS ===")
    print("\n--- Resultados CONTROL (5 criterios) ---")
    for puesto in CONTROL["puestos"]:
        gan, pts = recomendar(puesto, CONTROL["notas"], CONTROL["puestos"])
        print(f"  {puesto:<25} -> Gana: {gan:<7} | {pts}")

    print("\n--- Resultados PROPIO DeliFIIS (7 criterios) ---")
    for puesto in PROPIOS["puestos"]:
        gan, pts = recomendar(puesto, PROPIOS["notas"], PROPIOS["puestos"])
        print(f"  {puesto:<29} -> Gana: {gan:<7} | {pts}")

    print()
    return imprimir_verificaciones(verificar())


if __name__ == "__main__":
    raise SystemExit(main())