"""Modulo 6 - Deteccion por latidos y reasignacion de pedidos (Semana 13, R2).

Simulacion discreta: primero se reciben los latidos de t y despues se evalua
el timeout estricto. Una declaracion registra sospecha, no prueba una caida real.
"""

from __future__ import annotations

from dist_comun import (
    DUENOS_PEDIDOS,
    NODOS_CONTROL,
    NODOS_DELIFIIS,
    imprimir_verificaciones,
)


def _entero_no_negativo(nombre: str, valor: int) -> None:
    if not isinstance(valor, int) or isinstance(valor, bool) or valor < 0:
        raise ValueError(f"{nombre} debe ser un entero no negativo")


def declarar_fallas(timeout: int, llegadas: dict[str, list[int]], fin: int) -> dict[str, int]:
    """Devuelve {nodo: primera declaracion}, recorriendo t=0..fin inclusive.

    llegadas contiene los instantes enteros de recepcion por nodo. El reloj de
    vigilancia empieza en cero incluso si un nodo nunca envia. Un latido tardio
    no borra una declaracion previa; el resultado conserva la primera sospecha.
    """
    _entero_no_negativo("timeout", timeout)
    _entero_no_negativo("fin", fin)
    calendario = {}
    for nodo, instantes in llegadas.items():
        recepciones = set()
        for instante in instantes:
            _entero_no_negativo("instante de latido", instante)
            recepciones.add(instante)
        calendario[nodo] = recepciones

    ultimos = dict.fromkeys(calendario, 0)
    caidos = {}
    for t in range(fin + 1):
        for nodo, recepciones in calendario.items():
            if t in recepciones:
                ultimos[nodo] = t
            if nodo not in caidos and t - ultimos[nodo] > timeout:
                caidos[nodo] = t
    return caidos


def reasignar_pedidos(
        duenos: dict[str, str], caidos, vivos) -> dict[str, str]:
    """Copia los duenos y redistribuye secuencialmente con carga actualizada.

    Procesa pedidos en el orden de duenos. Solo participan nodos vivos de
    NODOS_DELIFIIS; un nodo declarado caido nunca se elige como destino.
    """
    caidos = set(caidos)
    vivos = set(vivos)
    if vivos - set(NODOS_DELIFIIS):
        raise ValueError("vivos contiene nodos ajenos a NODOS_DELIFIIS")
    destinos = [n for n in NODOS_DELIFIIS if n in vivos and n not in caidos]
    resultado = dict(duenos)
    pendientes = [p for p, nodo in duenos.items() if nodo in caidos]
    if pendientes and not destinos:
        raise ValueError("no hay nodos vivos para reasignar los pedidos")

    cargas = {n: sum(dueno == n for dueno in duenos.values()) for n in destinos}
    for pedido in pendientes:
        destino = min(destinos, key=lambda n: cargas[n])
        resultado[pedido] = destino
        cargas[destino] += 1
    return resultado


def _llegadas(nodos, intervalo: int, fin: int, cortes=None, perdidos=None):
    """Construye recepciones de los escenarios, sin cambiar los datos comunes."""
    cortes = {} if cortes is None else cortes
    perdidos = {} if perdidos is None else perdidos
    return {
        nodo: [t for t in range(0, fin + 1, intervalo)
               if t <= cortes.get(nodo, fin) and t not in perdidos.get(nodo, ())]
        for nodo in nodos
    }


def escenarios():
    """Devuelve datos y predicciones CONTROL/PROPIO para su contraste."""
    return [
        ("CONTROL - Practica dirigida", 30,
         _llegadas(NODOS_CONTROL, 2, 30,
                   {"Callao": 14}, {"Surco": {20, 22}}),
         [(4, {"Callao": 19, "Surco": 23}),
          (6, {"Callao": 21}), (8, {"Callao": 23})]),
        ("CONTROL - PPT Semana 13", 30,
         _llegadas(NODOS_CONTROL, 2, 30,
                   {"Callao": 12}, {"Surco": {20, 22, 24}}),
         [(4, {"Callao": 17, "Surco": 23}),
          (6, {"Callao": 19, "Surco": 25}), (10, {"Callao": 23})]),
        ("PROPIO - DeliFIIS", 60,
         _llegadas(NODOS_DELIFIIS, 3, 60,
                   {"Lince": 18}, {"Comas": {27, 30}, "Ate": {39, 42, 45}}),
         [(6, {"Lince": 25, "Comas": 31, "Ate": 43}),
          (9, {"Lince": 28, "Ate": 46}), (12, {"Lince": 31})]),
    ]


def _rechaza(funcion, *args) -> bool:
    try:
        funcion(*args)
    except ValueError:
        return True
    return False


def verificar() -> list[tuple[str, bool]]:
    """Contrasta los nueve resultados y los bordes de deteccion/reasignacion."""
    pruebas = []
    for etiqueta, fin, llegadas, casos in escenarios():
        for timeout, esperado in casos:
            pruebas.append((f"{etiqueta}: timeout={timeout}, esperado={esperado}",
                            declarar_fallas(timeout, llegadas, fin) == esperado))

    llegadas = {"nodo": [0, 3, 6]}
    originales = {n: list(ts) for n, ts in llegadas.items()}
    declarar_fallas(2, llegadas, 9)
    caidos = {"Lince": 31}
    vivos = [n for n in reversed(NODOS_DELIFIIS) if n not in caidos]
    duenos = dict(DUENOS_PEDIDOS)
    vivos_antes = list(vivos)
    reasignados = reasignar_pedidos(duenos, caidos, vivos)
    empate = reasignar_pedidos({"X": "Lince"}, {"Lince"}, ["Ate", "Rimac"])
    balanceo = reasignar_pedidos(
        {"X": "Lince", "Y": "Lince", "Z": "Lince"},
        {"Lince"}, ["Ate", "Rimac"],
    )
    pruebas.extend([
        ("BORDE: igualdad con timeout no declara caida",
         declarar_fallas(4, {"nodo": [0]}, 4) == {}),
        ("BORDE: fin es inclusivo y se exige > timeout",
         declarar_fallas(4, {"nodo": [0]}, 5) == {"nodo": 5}),
        ("BORDE: se recibe el latido antes de comprobar el timeout",
         declarar_fallas(2, {"nodo": [0, 3, 6]}, 6) == {}),
        ("BORDE: recuperacion conserva la primera falsa alarma",
         declarar_fallas(2, {"nodo": [0, 4, 8]}, 10) == {"nodo": 3}),
        ("BORDE: nodo sin latidos se vigila desde t=0",
         declarar_fallas(2, {"nodo": []}, 3) == {"nodo": 3}),
        ("BORDE: sin nodos no hay declaraciones", declarar_fallas(2, {}, 10) == {}),
        ("ENTRADAS: declarar_fallas no modifica llegadas", llegadas == originales),
        ("PROPIO: P2 de Lince se reasigna a Ate",
         reasignados == {**DUENOS_PEDIDOS, "P2": "Ate"}),
        ("PROPIO: reasignar no modifica duenos, caidos ni vivos",
         duenos == DUENOS_PEDIDOS and caidos == {"Lince": 31} and vivos == vivos_antes),
        ("PROPIO: empate respeta NODOS_DELIFIIS aunque vivos este invertido",
         empate == {"X": "Rimac"}),
        ("PROPIO: recalcula carga tras cada reasignacion",
         balanceo == {"X": "Rimac", "Y": "Ate", "Z": "Rimac"}),
        ("PROPIO: no selecciona un nodo caido incluido en vivos",
         reasignar_pedidos({"X": "Lince"}, {"Lince"}, ["Lince", "Ate"])
         == {"X": "Ate"}),
        ("PROPIO: sin caidas devuelve copia independiente",
         reasignar_pedidos(duenos, [], vivos) == duenos
         and reasignar_pedidos(duenos, [], vivos) is not duenos),
        ("ENTRADAS: rechaza reasignacion sin destino",
         _rechaza(reasignar_pedidos, {"X": "Lince"}, ["Lince"], [])),
        ("ENTRADAS: rechaza nodo vivo desconocido",
         _rechaza(reasignar_pedidos, {}, [], ["Desconocido"])),
        ("ENTRADAS: rechaza timeout negativo", _rechaza(declarar_fallas, -1, {}, 10)),
        ("ENTRADAS: rechaza fin no entero", _rechaza(declarar_fallas, 2, {}, 2.5)),
        ("ENTRADAS: rechaza latido negativo",
         _rechaza(declarar_fallas, 2, {"nodo": [-1]}, 10)),
    ])
    return pruebas


def main() -> int:
    print("=== MODULO 6 - LATIDOS Y REASIGNACION ===")
    print("Simulacion discreta: caida declarada si t - ultimo_latido > timeout.")
    for etiqueta, fin, llegadas, casos in escenarios():
        print(f"\n{etiqueta} (fin={fin})")
        for timeout, _esperado in casos:
            print(f"  timeout={timeout}: {declarar_fallas(timeout, llegadas, fin)}")
    print("\nPROPIO: al declarar caido solo Lince, P2 pasa a Ate:")
    print(reasignar_pedidos(
        DUENOS_PEDIDOS, {"Lince"}, [n for n in NODOS_DELIFIIS if n != "Lince"],
    ))
    print("Una perdida temporal puede producir una falsa alarma.")
    print("\n=== VERIFICACION ===")
    return imprimir_verificaciones(verificar())


if __name__ == "__main__":
    raise SystemExit(main())
