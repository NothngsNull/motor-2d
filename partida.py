"""Lo que se recuerda al morir o cambiar de escenario. Se borra al cerrar el juego."""

import random

import ajustes


class Partida:
    def __init__(self):
        self.muertes = 0
        self.generacion = 1  # siempre 1 mientras no se pueda tener más personajes
        self.nacer()

    def nacer(self):
        """Al empezar y después de cada muerte: se nace con magia o sin ella."""
        self.magia = random.random() < ajustes.PROBABILIDAD_MAGIA
