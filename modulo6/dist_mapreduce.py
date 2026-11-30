"""Modulo 6 - MapReduce de ventas y referencias de DeliFIIS (Semana 13, R2).

Simulacion secuencial en memoria. Los reintentos sustituyen la contribucion del
mismo fragmento antes de reducir, incluso si su primer intento habia terminado.
"""

from __future__ import annotations

from dist_comun import (
    CONJUNTO_OFICIAL, NODOS_CONTROL, NODOS_DELIFIIS,
    dividir_en_bloques, imprimir_verificaciones,
)
from reemplazo_cocina import cadena_cocina
from simulador_planificacion import CONJUNTO_EQUIPO


def mapear(fragmento, clave_fn):
    """Transforma cada registro en (clave_fn(registro), 1)."""
    return [(clave_fn(elemento), 1) for elemento in fragmento]


def barajar(pares):
    """Agrupa un iterable de pares por clave conservando sus valores."""
    grupos = {}
    for clave, valor in pares:
        grupos.setdefault(clave, []).append(valor)
    return grupos


def reducir(agrupados):
    """Suma los valores de cada clave sin modificar los grupos."""
    return {clave: sum(valores) for clave, valores in agrupados.items()}


def mapreduce(fragmentos, clave_fn, nodo_caido=None):
    """Devuelve (conteo_por_nodo, resultado) para {nodo: fragmento}.

    conteo_por_nodo es {nodo: {clave: cantidad}} del trabajo aceptado. Cada
    entrada identifica un fragmento distinto, aunque contenga datos iguales.
    Si nodo_caido se indica, su fragmento se reprocesa en el nodo con menos
    registros aceptados (empate: orden de fragmentos). Se sustituye el intento
    anterior, no se agrega. El nodo caido queda con conteo vacio.
    """
    if not callable(clave_fn):
        raise TypeError("clave_fn debe ser invocable")
    if nodo_caido is not None and nodo_caido not in fragmentos:
        raise ValueError("el nodo caido no pertenece a fragmentos")
    vivos = [n for n in fragmentos if n != nodo_caido]
    if nodo_caido is not None and not vivos:
        raise ValueError("no hay otro nodo para reprocesar el fragmento")

    # Materializa una vez: permite reintentar incluso entradas generadoras.
    datos = {n: list(fragmento) for n, fragmento in fragmentos.items()}
    contribuciones = {n: mapear(fragmento, clave_fn) for n, fragmento in datos.items()}
    ejecutores = {n: n for n in datos}
    if nodo_caido is not None:
        destino = min(vivos, key=lambda n: len(datos[n]))
        contribuciones[nodo_caido] = mapear(datos[nodo_caido], clave_fn)
        ejecutores[nodo_caido] = destino

    pares_por_nodo = {n: [] for n in datos}
    for fragmento_id, pares in contribuciones.items():
        pares_por_nodo[ejecutores[fragmento_id]].extend(pares)
    conteo_por_nodo = {
        nodo: reducir(barajar(pares)) for nodo, pares in pares_por_nodo.items()
    }
    resultado = reducir(barajar(
        par for pares in contribuciones.values() for par in pares
    ))
    return conteo_por_nodo, resultado


def ventas_control():
    """CONTROL CocinaPeru Express: ventas exactas de la practica dirigida."""
    return dict(zip(NODOS_CONTROL, [
        ["ceviche", "causa", "ceviche", "anticucho", "causa", "ceviche"],
        ["anticucho", "anticucho", "ceviche", "causa"],
        ["causa", "causa", "ceviche", "anticucho", "ceviche"],
    ]))


def fragmentos_cocina(conjunto):
    """Reutiliza la cadena RR y el particionador comun en cuatro nodos."""
    bloques = dividir_en_bloques(cadena_cocina(conjunto), 4)
    return dict(zip(NODOS_DELIFIIS[:4], bloques))


def _pedido(referencia):
    return referencia.split(":", 1)[0]


def _identidad(elemento):
    return elemento


def verificar() -> list[tuple[str, bool]]:
    control = ventas_control()
    local_c, resultado_c = mapreduce(control, _identidad)
    oficial = fragmentos_cocina("oficial")
    equipo = fragmentos_cocina("equipo")
    local_o, pedidos_o = mapreduce(oficial, _pedido)
    _, paginas_o = mapreduce(oficial, _identidad)
    _, pedidos_e = mapreduce(equipo, _pedido)
    paginas_esperadas = {
        "P1:0": 3, "P1:1": 2, "P2:0": 2, "P2:1": 1,
        "P3:0": 4, "P3:1": 2, "P3:2": 2,
        "P4:0": 3, "P4:1": 2, "P4:2": 1,
    }
    pruebas = [
        ("MAP: aplica clave_fn y conserva multiplicidad",
         mapear(["P1:0", "P1:1"], _pedido) == [("P1", 1), ("P1", 1)]),
        ("SHUFFLE: agrupa pares de claves intercaladas",
         barajar([("A", 1), ("B", 2), ("A", 3)]) == {"A": [1, 3], "B": [2]}),
        ("REDUCE: suma los valores, no solo la cantidad de pares",
         reducir({"A": [2, 3], "B": []}) == {"A": 5, "B": 0}),
        ("CONTROL: sedes con 6, 4 y 5 ventas",
         [sum(c.values()) for c in local_c.values()] == [6, 4, 5]),
        ("CONTROL: Anticucho=4, Causa=5, Ceviche=6, total=15",
         resultado_c == {"anticucho": 4, "causa": 5, "ceviche": 6}
         and sum(resultado_c.values()) == 15),
        ("PROPIO oficial: 22 referencias y bloques 6,6,6,4",
         sum(map(len, oficial.values())) == 22
         and list(map(len, oficial.values())) == [6, 6, 6, 4]),
        ("PROPIO oficial: P1=5, P2=3, P3=8, P4=6",
         pedidos_o == {"P1": 5, "P2": 3, "P3": 8, "P4": 6}),
        ("PROPIO oficial: conteos coinciden con duraciones de M1",
         pedidos_o == {p.id: p.duracion for p in CONJUNTO_OFICIAL}),
        ("PROPIO oficial: los diez conteos por pagina coinciden",
         paginas_o == paginas_esperadas),
        ("PROPIO oficial: conteos locales conservan total por bloque",
         [sum(c.values()) for c in local_o.values()] == [6, 6, 6, 4]),
        ("PROPIO equipo: 21 referencias y bloques 6,6,6,3",
         sum(map(len, equipo.values())) == 21
         and list(map(len, equipo.values())) == [6, 6, 6, 3]),
        ("PROPIO equipo: Q1=4, Q2=7, Q3=2, Q4=5, Q5=3",
         pedidos_e == {"Q1": 4, "Q2": 7, "Q3": 2, "Q4": 5, "Q5": 3}),
        ("PROPIO equipo: conteos coinciden con duraciones de M1",
         pedidos_e == {p.id: p.duracion for p in CONJUNTO_EQUIPO}),
    ]
    for etiqueta, fragmentos, clave, esperado in (
        ("CONTROL", control, _identidad, resultado_c),
        ("PROPIO oficial pedidos", oficial, _pedido, pedidos_o),
        ("PROPIO oficial paginas", oficial, _identidad, paginas_o),
        ("PROPIO equipo", equipo, _pedido, pedidos_e),
    ):
        antes = {n: list(xs) for n, xs in fragmentos.items()}
        for nodo in fragmentos:
            locales, recuperado = mapreduce(fragmentos, clave, nodo_caido=nodo)
            pruebas.append((f"RECUPERACION {etiqueta}: caida de {nodo}, sin duplicados",
                            recuperado == esperado and locales[nodo] == {}
                            and sum(sum(c.values()) for c in locales.values())
                            == sum(esperado.values())))
        pruebas.append((f"ENTRADAS {etiqueta}: fragmentos intactos", fragmentos == antes))

    grupos = {"A": [1, 2], "B": [3]}
    reducir(grupos)
    pruebas.extend([
        ("BORDE: sin fragmentos", mapreduce({}, _identidad) == ({}, {})),
        ("BORDE: fragmentos vacios",
         mapreduce({"A": [], "B": []}, _identidad) == ({"A": {}, "B": {}}, {})),
        ("BORDE: datos iguales en fragmentos distintos cuentan ambos",
         mapreduce({"A": ["x"], "B": ["x"]}, _identidad)[1] == {"x": 2}),
        ("BORDE: reintento permite un fragmento generador",
         mapreduce({"A": iter(["x", "x"]), "B": []}, _identidad, "A")
         == ({"A": {}, "B": {"x": 2}}, {"x": 2})),
        ("ENTRADAS: reducir no modifica grupos", grupos == {"A": [1, 2], "B": [3]}),
    ])
    for nombre, fragmentos, caido in (
        ("nodo desconocido", {"A": []}, "Z"),
        ("sin supervivientes", {"A": ["x"]}, "A"),
    ):
        rechazado = False
        try:
            mapreduce(fragmentos, _identidad, nodo_caido=caido)
        except ValueError:
            rechazado = True
        pruebas.append((f"ENTRADAS: rechaza {nombre}", rechazado))
    return pruebas


def main() -> int:
    print("=== MODULO 6 - MAPREDUCE (simulacion en memoria) ===")
    control = ventas_control()
    print("\nCONTROL - CocinaPeru Express (practica dirigida)")
    locales, resultado = mapreduce(control, _identidad)
    print(f"Ventas por nodo: { {n: sum(c.values()) for n, c in locales.items()} }")
    print(f"Platos: {resultado}; total={sum(resultado.values())}")
    for conjunto in ("oficial", "equipo"):
        fragmentos = fragmentos_cocina(conjunto)
        _, pedidos = mapreduce(fragmentos, _pedido)
        _, paginas = mapreduce(fragmentos, _identidad)
        caido = NODOS_DELIFIIS[1]
        locales, recuperado = mapreduce(fragmentos, _pedido, nodo_caido=caido)
        print(f"\nPROPIO - DeliFIIS {conjunto}")
        print(f"Bloques: {list(map(len, fragmentos.values()))}")
        print(f"Pedidos: {pedidos}; total={sum(pedidos.values())}")
        print(f"Paginas: {paginas}")
        print(f"Caida simulada de {caido}: {recuperado}")
        print(f"Registros aceptados por nodo: { {n: sum(c.values()) for n, c in locales.items()} }")
    print("\n=== VERIFICACION ===")
    return imprimir_verificaciones(verificar())


if __name__ == "__main__":
    raise SystemExit(main())
