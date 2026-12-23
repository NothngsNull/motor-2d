"""Enemigos: el básico, que persigue al cubo, y el jefe."""

import math
import random

import pygame
from pygame.math import Vector2

import ajustes
import misiones


class Enemigo:
    tipo = misiones.ENEMIGO
    tamano = ajustes.TAMANO_ENEMIGO
    color = ajustes.COLOR_ENEMIGO

    def __init__(self, oleada):
        margen = self.tamano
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

    def perseguir(self, dt, objetivo):
        hacia = objetivo - self.posicion
        if hacia:
            self.posicion += hacia.normalize() * self.rapidez * dt

    def actualizar(self, dt, objetivo):
        self.destello = max(0.0, self.destello - dt)
        self.perseguir(dt, objetivo)
        self.posicion += self.empuje * dt
        self.empuje *= math.exp(-8 * dt)

    def toca(self, cubo):
        distancia = (self.tamano + ajustes.TAMANO_CUBO) / 2
        diferencia = self.posicion - cubo.posicion
        return abs(diferencia.x) < distancia and abs(diferencia.y) < distancia

    def atacar(self, cubo):
        if self.toca(cubo):
            cubo.recibir_dano()

    def dibujar(self, pantalla):
        rect = pygame.Rect(0, 0, self.tamano, self.tamano)
        rect.center = self.posicion
        color = ajustes.COLOR_DASH if self.destello > 0 else self.color
        pygame.draw.rect(pantalla, color, rect, border_radius=4)


class Jefe(Enemigo):
    """Persigue, avisa con un círculo y da un golpe que mata al que esté dentro.

    Después del golpe queda quieto un momento: ahí conviene pegarle.
    """

    tipo = misiones.JEFE
    tamano = ajustes.TAMANO_JEFE
    color = ajustes.COLOR_JEFE

    def __init__(self, oleada):
        super().__init__(oleada)
        self.posicion = Vector2(ajustes.ANCHO + self.tamano, ajustes.ALTO / 2)
        # El segundo jefe tiene el doble de vida, el tercero el triple...
        self.vida_maxima = ajustes.JEFE_VIDA * max(1, oleada // ajustes.OLEADAS_POR_JEFE)
        self.vida = self.vida_maxima
        self.rapidez = ajustes.JEFE_VELOCIDAD
        self.estado = "perseguir"
        self.reloj = 0.0
        self.golpe_listo = False

    def recibir_dano(self, cantidad, direccion):
        super().recibir_dano(cantidad, direccion)
        self.empuje = Vector2()  # es muy pesado para empujarlo

    def actualizar(self, dt, objetivo):
        self.destello = max(0.0, self.destello - dt)
        self.reloj = max(0.0, self.reloj - dt)
        if self.estado == "perseguir":
            self.perseguir(dt, objetivo)
            if self.posicion.distance_to(objetivo) < ajustes.JEFE_DISTANCIA_ATAQUE:
                self.estado = "aviso"
                self.reloj = ajustes.JEFE_AVISO
        elif self.reloj <= 0:
            if self.estado == "aviso":
                self.golpe_listo = True
                self.estado = "descanso"
                self.reloj = ajustes.JEFE_DESCANSO
            else:
                self.estado = "perseguir"

    def atacar(self, cubo):
        super().atacar(cubo)
        if self.golpe_listo:
            self.golpe_listo = False
            if self.posicion.distance_to(cubo.posicion) < ajustes.JEFE_RADIO_GOLPE:
                cubo.recibir_golpe_mortal()

    def dibujar(self, pantalla):
        radio = ajustes.JEFE_RADIO_GOLPE
        if self.estado == "aviso":
            avance = 1 - self.reloj / ajustes.JEFE_AVISO
            self._dibujar_zona(pantalla, radio * avance, 90)
            pygame.draw.circle(pantalla, ajustes.COLOR_ENEMIGO, self.posicion, radio, 3)
        elif self.estado == "descanso" and self.reloj > ajustes.JEFE_DESCANSO - 0.15:
            self._dibujar_zona(pantalla, radio, 220)
        super().dibujar(pantalla)
        for lado in (-18, 18):
            pygame.draw.circle(pantalla, ajustes.COLOR_ENEMIGO, self.posicion + (lado, -8), 8)

    def _dibujar_zona(self, pantalla, radio, opacidad):
        zona = pygame.Surface((radio * 2, radio * 2), pygame.SRCALPHA)
        pygame.draw.circle(zona, (*ajustes.COLOR_ENEMIGO, opacidad), (radio, radio), radio)
        pantalla.blit(zona, zona.get_rect(center=self.posicion))


def separar(enemigos):
    """Empuja a los enemigos encimados para que no se junten en un solo punto."""
    for i, a in enumerate(enemigos):
        for b in enemigos[i + 1:]:
            diferencia = a.posicion - b.posicion
            distancia = diferencia.length()
            minima = (a.tamano + b.tamano) / 2
            if 0 < distancia < minima:
                correccion = diferencia * ((minima - distancia) / distancia / 2)
                a.posicion += correccion
                b.posicion -= correccion
