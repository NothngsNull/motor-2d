"""Lo que se recuerda al morir o cambiar de escenario. Se borra al cerrar el juego."""

import random

import ajustes
from misiones import crear_misiones


class Partida:
    def __init__(self):
        self.muertes = 0
        self.generacion = 1  # siempre 1 mientras no se pueda tener más personajes
        # Esto se conserva al morir.
        self.monedas = ajustes.MONEDAS_INICIALES
        self.casa = False
        self.misiones = crear_misiones()
        self.nacer()

    def nacer(self):
        """Al empezar y después de cada muerte: se nace con magia o sin ella."""
        self.magia = random.random() < ajustes.PROBABILIDAD_MAGIA
        self.oleada = ajustes.OLEADA_INICIAL  # último descanso alcanzado

    def registrar_derrota(self, tipo):
        """Avanza las misiones y devuelve las monedas ganadas."""
        ganadas = 0
        for mision in self.misiones:
            if mision.objetivo != tipo:
                continue
            mision.progreso += 1
            if mision.progreso >= mision.meta:
                mision.progreso = 0
                mision.veces += 1
                ganadas += mision.premio
        self.monedas += ganadas
        return ganadas
