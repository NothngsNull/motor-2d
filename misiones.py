"""Misiones del tablero. Todas están activas y se repiten al completarlas."""

ENEMIGO = "enemigo"
JEFE = "jefe"


class Mision:
    def __init__(self, clave, nombre, objetivo, meta, premio):
        self.clave = clave  # la identifica en el guardado: no la cambies
        self.nombre = nombre
        self.objetivo = objetivo  # qué hay que derrotar: ENEMIGO o JEFE
        self.meta = meta
        self.premio = premio  # monedas
        self.progreso = 0
        self.veces = 0  # cuántas veces se ha completado


def crear_misiones():
    return [
        Mision("enemigos_10", "Derrota 10 enemigos", ENEMIGO, 10, 30),
        Mision("enemigos_30", "Derrota 30 enemigos", ENEMIGO, 30, 120),
        Mision("jefe_1", "Derrota a un jefe", JEFE, 1, 500),
    ]
