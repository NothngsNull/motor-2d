"""Personajes y lugares de la aldea. Por ahora están quietos y solo dicen una frase."""

import pygame
from pygame.math import Vector2

import ajustes


class Lugar:
    """Un punto de la aldea con el que se interactúa usando F."""

    def __init__(self, zona):
        self.zona = zona
        self.posicion = Vector2(zona.center)


class Npc:
    def __init__(self, x, y, color, dialogo="[desarrollo]", nombre=""):
        self.posicion = Vector2(x, y)
        self.color = color
        self.dialogo = dialogo
        self.nombre = nombre
        self.zona = pygame.Rect(0, 0, ajustes.TAMANO_NPC, ajustes.TAMANO_NPC)
        self.zona.center = (x, y)

    def dibujar(self, pantalla):
        pygame.draw.rect(pantalla, self.color, self.zona, border_radius=6)
        for lado in (-6, 6):
            ojo = self.posicion + (lado, -3)
            pygame.draw.circle(pantalla, ajustes.COLOR_FONDO, ojo, 3)
