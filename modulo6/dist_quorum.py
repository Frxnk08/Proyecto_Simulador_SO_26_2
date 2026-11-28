"""Modulo 6 - Replicacion y quorum (Parte D de la practica de la semana 13).

Parte teorica (formulas) + replicas REALES: cada nodo es un SistemaArchivosIntegrado
distinto (S9/S10) y la integridad se revisa con la huella SHA-256 de S11.
"""

from __future__ import annotations

from itertools import combinations

from dist_comun import NODOS_DELIFIIS, RUTA_FICHA_P3, imprimir_verificaciones
from fs_integracion import SistemaArchivosIntegrado
from sec_cifrado import huella

NUEVO_CONTENIDO = b"Ficha Tecnica Receta DeliFIIS [P3] Anticuchos - v2 receta revisada por el chef"

# (W, R, cumple R+W>N, viejas, total, fallos escritura, fallos lectura)
CONTROL_PRACTICA_N5 = [
    (1, 1, False, 4, 5, 4, 4),
    (2, 2, False, 3, 10, 3, 3),
    (3, 3, True, 0, 10, 2, 2),
    (4, 2, True, 0, 10, 1, 3),
    (3, 2, False, 1, 10, 2, 3),
]
CONTROL_PPT_N3 = [
    (1, 1, False, 2, 3, 2, 2),
    (2, 1, False, 1, 3, 1, 2),
    (2, 2, True, 0, 3, 1, 1),
    (3, 1, True, 0, 3, 0, 2),
    (3, 3, True, 0, 1, 0, 0),
]
PROPIO_N5 = [
    (1, 1, False, 4, 5, 4, 4),
    (2, 2, False, 3, 10, 3, 3),
    (3, 3, True, 0, 10, 2, 2),
    (4, 2, True, 0, 10, 1, 3),
    (2, 4, True, 0, 5, 3, 1),
    (5, 1, True, 0, 5, 0, 4),
    (1, 5, True, 0, 1, 4, 0),
]
HUELLA_P3_ORIGINAL = "f166fbb2571aed18"  # primeros 16 hex (valor medido en el prototipo)


def lecturas_viejas(n: int, w: int, r: int) -> tuple[int, int]:
    """La escritura llega a las primeras w replicas; cuenta los conjuntos de r replicas sin el dato nuevo."""
    if not (1 <= w <= n and 1 <= r <= n):
        raise ValueError("W y R deben estar entre 1 y N")
    escritas = set(range(w))
    conjuntos = list(combinations(range(n), r))
    viejas = [c for c in conjuntos if not (set(c) & escritas)]
    return len(viejas), len(conjuntos)


def tolera(n: int, w: int, r: int) -> tuple[int, int]:
    """Fallos que toleran la escritura (N-W) y la lectura (N-R)."""
    return n - w, n - r


def fila(n: int, w: int, r: int) -> tuple:
    viejas, total = lecturas_viejas(n, w, r)
    fe, fl = tolera(n, w, r)
    return (w, r, r + w > n, viejas, total, fe, fl)


class Replicas:
    """N nodos, cada uno con su propio disco (SistemaArchivosIntegrado) y su version de la ficha."""

    def __init__(self, n: int = 5, ruta: str = RUTA_FICHA_P3):
        self.ruta = ruta
        self.nombres = list(NODOS_DELIFIIS[:n]) if n <= len(NODOS_DELIFIIS) else [f"N{i}" for i in range(n)]
        self.nodos = [SistemaArchivosIntegrado() for _ in range(n)]
        self.versiones = [1] * n

    def leer_nodo(self, i: int) -> bytes:
        return self.nodos[i].abrir_ficha(self.ruta, "chef", "r")["contenido"]

    def escribir(self, w: int, contenido: bytes = NUEVO_CONTENIDO) -> None:
        """Escribe la nueva version en los primeros w nodos."""
        for i in range(w):
            self.nodos[i].escribir_ficha(self.ruta, contenido, "chef")
            self.versiones[i] += 1

    def corromper(self, i: int, contenido: bytes) -> None:
        """Cambia el contenido de un nodo SIN subir su version (replica corrupta)."""
        self.nodos[i].escribir_ficha(self.ruta, contenido, "chef")

    def leer(self, conjunto: tuple[int, ...]) -> dict:
        """Lee de r nodos: toma la version mas alta y, entre ellas, la huella mayoritaria."""
        datos = [(i, self.versiones[i], huella(self.leer_nodo(i))) for i in conjunto]
        mejor = max(v for _, v, _ in datos)
        de_mejor = [(i, h) for i, v, h in datos if v == mejor]
        votos: dict[str, int] = {}
        for _, h in de_mejor:
            votos[h] = votos.get(h, 0) + 1
        ganadora = max(votos, key=lambda h: (votos[h], h))
        corruptas = [i for i, h in de_mejor if h != ganadora]
        return {"version": mejor, "huella": ganadora, "corruptas": corruptas}


def contar_viejas_reales(n: int, w: int, r: int) -> tuple[int, int]:
    """Escribe v2 en w nodos reales y cuenta los conjuntos de r nodos que leen aun la v1."""
    rep = Replicas(n)
    rep.escribir(w)
    viejas = total = 0
    for conjunto in combinations(range(n), r):
        total += 1
        if rep.leer(conjunto)["version"] < 2:
            viejas += 1
    return viejas, total


def verificar() -> list[tuple[str, bool]]:
    res: list[tuple[str, bool]] = []
    # CONTROL (practica N=5 y PPT N=3)
    for w, r, *_ in CONTROL_PRACTICA_N5:
        res.append((f"CONTROL practica N=5 (W={w},R={r})", fila(5, w, r) == next(f for f in CONTROL_PRACTICA_N5 if f[:2] == (w, r))))
    for w, r, *_ in CONTROL_PPT_N3:
        res.append((f"CONTROL PPT N=3 (W={w},R={r})", fila(3, w, r) == next(f for f in CONTROL_PPT_N3 if f[:2] == (w, r))))
    # PROPIO (N=5, pares nuevos y repetidos)
    for esperado in PROPIO_N5:
        w, r = esperado[:2]
        res.append((f"PROPIO N=5 (W={w},R={r})", fila(5, w, r) == esperado))
    # Replicas reales: el conteo real debe coincidir con la formula
    for w, r in ((3, 3), (1, 1), (2, 2)):
        res.append((f"REAL replicas S10: W={w},R={r} coincide con la formula",
                    contar_viejas_reales(5, w, r) == lecturas_viejas(5, w, r)))
    rep = Replicas(5)
    h1 = huella(rep.leer_nodo(4))
    res.append(("REAL huella de la ficha P3 original (S11)", h1.startswith(HUELLA_P3_ORIGINAL)))
    rep.escribir(3)
    res.append(("REAL la v2 cambia la huella", huella(rep.leer_nodo(0)) != h1))
    rep.corromper(1, b"contenido alterado")
    lec = rep.leer((0, 1, 2))
    res.append(("REAL replica corrupta detectada por voto (nodo 1)", lec["corruptas"] == [1] and lec["version"] == 2))
    res.append(("DECISION fichas: (W=3,R=3) cumple R+W>N y tolera 2/2", fila(5, 3, 3)[2] and fila(5, 3, 3)[5:] == (2, 2)))
    res.append(("DECISION pedidos: (1,1) no garantiza lo ultimo pero tolera 4/4", not fila(5, 1, 1)[2] and fila(5, 1, 1)[5:] == (4, 4)))
    return res


def main() -> int:
    print("=== MODULO 6 - REPLICACION Y QUORUM ===")
    print("W R  R+W>N  viejas/total  fallos(esc/lec)")
    for etiqueta, n, filas in (("CONTROL practica N=5", 5, CONTROL_PRACTICA_N5),
                               ("CONTROL PPT N=3", 3, CONTROL_PPT_N3),
                               ("PROPIO N=5", 5, PROPIO_N5)):
        print(f"\n{etiqueta}")
        for w, r, *_ in filas:
            _, _, ok, v, t, fe, fl = fila(n, w, r)
            print(f"{w} {r}  {'si' if ok else 'no':<5}  {v}/{t:<3}        {fe}/{fl}")
    return imprimir_verificaciones(verificar())


if __name__ == "__main__":
    raise SystemExit(main())