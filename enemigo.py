"""Enemigo básico: aparece fuera de la pantalla y persigue al cubo."""

import math
import random

import pygame
from pygame.math import Vector2

import ajustes


class Enemigo:
    def __init__(self, oleada):
        margen = ajustes.TAMANO_ENEMIGO
        if random.random() < 0.5:
            x = random.choice((-margen, ajustes.ANCHO + margen))
            y = random.uniform(0, ajustes.ALTO)
        else:
            x = random.uniform(0, ajustes.ANCHO)
            y = random.choice((-margen, ajustes.ALTO + margen))
        self.posicion = Vector2(x, y)
        self.empuje = Vector2()
        self.vida = ajustes.ENEMIGO_VIDA + oleada // 4
        self.rapidez = min(
            ajustes.ENEMIGO_VELOCIDAD + ajustes.ENEMIGO_VELOCIDAD_POR_OLEADA * (oleada - 1),
            ajustes.ENEMIGO_VELOCIDAD_MAXIMA,
        ) * random.uniform(0.85, 1.15)
        self.destello = 0.0  # se ve blanco un instante al recibir daño

    def recibir_dano(self, cantidad, direccion):
        self.vida -= cantidad
        self.empuje = direccion * ajustes.GOLPE_EMPUJE
        self.destello = 0.1

    def actualizar(self, dt, objetivo):
        self.destello = max(0.0, self.destello - dt)
        hacia = objetivo - self.posicion
        if hacia:
            self.posicion += hacia.normalize() * self.rapidez * dt
        self.posicion += self.empuje * dt
        self.empuje *= math.exp(-8 * dt)

    def toca(self, cubo):
        distancia = (ajustes.TAMANO_ENEMIGO + ajustes.TAMANO_CUBO) / 2
        diferencia = self.posicion - cubo.posicion
        return abs(diferencia.x) < distancia and abs(diferencia.y) < distancia

    def dibujar(self, pantalla):
        rect = pygame.Rect(0, 0, ajustes.TAMANO_ENEMIGO, ajustes.TAMANO_ENEMIGO)
        rect.center = self.posicion
        color = ajustes.COLOR_DASH if self.destello > 0 else ajustes.COLOR_ENEMIGO
        pygame.draw.rect(pantalla, color, rect, border_radius=4)


def separar(enemigos):
    """Empuja a los enemigos encimados para que no se junten en un solo punto."""
    for i, a in enumerate(enemigos):
        for b in enemigos[i + 1:]:
            diferencia = a.posicion - b.posicion
            distancia = diferencia.length()
            if 0 < distancia < ajustes.TAMANO_ENEMIGO:
                correccion = diferencia * ((ajustes.TAMANO_ENEMIGO - distancia) / distancia / 2)
                a.posicion += correccion
                b.posicion -= correccion
