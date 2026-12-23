"""Magia. Por ahora existe un solo elemento: energía."""

import pygame

import ajustes


class BolaEnergia:
    def __init__(self, posicion, direccion):
        self.posicion = posicion.copy()
        self.direccion = direccion.copy()
        self.activa = True

    def actualizar(self, dt):
        self.posicion += self.direccion * ajustes.ENERGIA_VELOCIDAD * dt
        zona = pygame.Rect(0, 0, ajustes.ANCHO, ajustes.ALTO).inflate(60, 60)
        if not zona.collidepoint(self.posicion):
            self.activa = False

    def toca(self, enemigo):
        distancia = ajustes.ENERGIA_RADIO + ajustes.TAMANO_ENEMIGO / 2
        return self.posicion.distance_to(enemigo.posicion) < distancia

    def dibujar(self, pantalla):
        pygame.draw.circle(pantalla, ajustes.COLOR_ENERGIA, self.posicion, ajustes.ENERGIA_RADIO)
        pygame.draw.circle(pantalla, ajustes.COLOR_DASH, self.posicion, ajustes.ENERGIA_RADIO // 2)
