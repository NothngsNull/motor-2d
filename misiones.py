"""Misiones del tablero. Todas están activas y se repiten al completarlas."""

ENEMIGO = "enemigo"
JEFE = "jefe"


class Mision:
    def __init__(self, nombre, objetivo, meta, premio):
        self.nombre = nombre
        self.objetivo = objetivo  # qué hay que derrotar: ENEMIGO o JEFE
        self.meta = meta
        self.premio = premio  # monedas
        self.progreso = 0
        self.veces = 0  # cuántas veces se ha completado


def crear_misiones():
    return [
        Mision("Derrota 10 enemigos", ENEMIGO, 10, 30),
        Mision("Derrota 30 enemigos", ENEMIGO, 30, 120),
        Mision("Derrota a un jefe", JEFE, 1, 500),
    ]
