"""El cubo: movimiento en 8 direcciones, dash, golpe hacia el mouse, vida, stamina y mana."""

import math

import pygame
from pygame.math import Vector2

import ajustes

# Teclas de movimiento y hacia dónde llevan (y crece hacia abajo).
DIRECCIONES = {
    pygame.K_w: (0, -1), pygame.K_UP: (0, -1),
    pygame.K_s: (0, 1), pygame.K_DOWN: (0, 1),
    pygame.K_a: (-1, 0), pygame.K_LEFT: (-1, 0),
    pygame.K_d: (1, 0), pygame.K_RIGHT: (1, 0),
}


class Cubo:
    def __init__(self, x, y):
        self.posicion = Vector2(x, y)  # centro del cubo
        self.velocidad = Vector2()
        self.mirando = Vector2(1, 0)  # hacia el mouse: ahí golpea y dispara
        self.vida = ajustes.VIDA_CUBO
        self.invulnerable = 0.0
        self.stamina = ajustes.STAMINA_MAXIMA
        self.pausa_stamina = 0.0
        self.mana = ajustes.MANA_MAXIMO
        self.aviso_stamina = 0.0  # la barra se ve roja si no alcanza
        self.aviso_mana = 0.0
        self.ultimo_toque = None  # última tecla de movimiento apretada
        self.tiempo_toque = 0.0
        self.direccion_dash = Vector2()
        self.dash_restante = 0.0
        self.espera_dash = 0.0
        self.golpe_restante = 0.0
        self.espera_golpe = 0.0
        self.direccion_golpe = Vector2(1, 0)
        self.golpeados = set()  # enemigos ya tocados por el golpe actual
        self.estela = []  # pares [posición, tiempo de vida]

    # --- Entrada ---

    def evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key in DIRECCIONES:
                self._tocar_direccion(evento.key)
            elif evento.key == pygame.K_LSHIFT:
                self.iniciar_dash()
            elif evento.key == pygame.K_e:
                self.iniciar_golpe()
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            self.iniciar_golpe()

    def _tocar_direccion(self, tecla):
        """Dos toques rápidos de la misma tecla hacen un dash."""
        if tecla == self.ultimo_toque and self.tiempo_toque > 0:
            self.ultimo_toque = None  # el siguiente dash necesita otros dos toques
            self.iniciar_dash(Vector2(DIRECCIONES[tecla]))
        else:
            self.ultimo_toque = tecla
            self.tiempo_toque = ajustes.DOBLE_TOQUE

    def leer_direccion(self):
        teclas = pygame.key.get_pressed()
        direccion = Vector2(
            (teclas[pygame.K_d] or teclas[pygame.K_RIGHT]) - (teclas[pygame.K_a] or teclas[pygame.K_LEFT]),
            (teclas[pygame.K_s] or teclas[pygame.K_DOWN]) - (teclas[pygame.K_w] or teclas[pygame.K_UP]),
        )
        # Sin normalizar, moverse en diagonal sería más rápido.
        return direccion.normalize() if direccion else direccion

    def apuntar(self):
        hacia = Vector2(pygame.mouse.get_pos()) - self.posicion
        if hacia:  # con el mouse justo en el centro conserva la dirección anterior
            self.mirando = hacia.normalize()

    # --- Acciones ---

    def gastar_stamina(self, costo):
        """Descuenta y devuelve True, o avisa y devuelve False si no alcanza."""
        if self.stamina < costo:
            self.aviso_stamina = ajustes.AVISO_DURACION
            return False
        self.stamina -= costo
        self.pausa_stamina = ajustes.STAMINA_PAUSA
        return True

    def gastar_mana(self, costo):
        if self.mana < costo:
            self.aviso_mana = ajustes.AVISO_DURACION
            return False
        self.mana -= costo
        return True

    def iniciar_dash(self, direccion=None):
        if self.dash_restante > 0 or self.espera_dash > 0:
            return
        if not self.gastar_stamina(ajustes.COSTO_DASH):
            return
        # Hacia donde te mueves; si estás quieto, hacia la tecla tocada o el mouse.
        self.apuntar()
        self.direccion_dash = self.leer_direccion() or direccion or self.mirando.copy()
        self.dash_restante = ajustes.DASH_DURACION

    def iniciar_golpe(self):
        if self.espera_golpe > 0 or not self.gastar_stamina(ajustes.COSTO_GOLPE):
            return
        self.apuntar()
        self.direccion_golpe = self.mirando.copy()
        self.golpe_restante = ajustes.GOLPE_DURACION
        self.espera_golpe = ajustes.GOLPE_ESPERA
        self.golpeados = set()

    def golpe_alcanza(self, enemigo):
        """True una sola vez por golpe para cada enemigo dentro del arco."""
        if self.golpe_restante <= 0 or enemigo in self.golpeados:
            return False
        hacia = enemigo.posicion - self.posicion
        if hacia.length() > ajustes.GOLPE_ALCANCE + enemigo.tamano / 2:
            return False
        pegado = hacia.length() < (ajustes.TAMANO_CUBO + enemigo.tamano) / 2
        # angle_to puede dar valores fuera de -180..180; esto los lleva a ese rango.
        angulo = (self.direccion_golpe.angle_to(hacia) + 180) % 360 - 180
        if not pegado and abs(angulo) > ajustes.GOLPE_ANGULO:
            return False
        self.golpeados.add(enemigo)
        return True

    def recibir_dano(self):
        if self.invulnerable > 0 or self.dash_restante > 0:
            return
        self.vida -= 1
        self.invulnerable = ajustes.INVULNERABLE

    def recibir_golpe_mortal(self):
        """Solo el dash salva de este golpe."""
        if self.dash_restante <= 0:
            self.vida = 0

    # --- Lógica ---

    def actualizar(self, dt):
        direccion = self.leer_direccion()
        self.invulnerable = max(0.0, self.invulnerable - dt)
        self.golpe_restante = max(0.0, self.golpe_restante - dt)
        self.espera_golpe = max(0.0, self.espera_golpe - dt)
        self.tiempo_toque = max(0.0, self.tiempo_toque - dt)
        self.aviso_stamina = max(0.0, self.aviso_stamina - dt)
        self.aviso_mana = max(0.0, self.aviso_mana - dt)
        self.mana = min(ajustes.MANA_MAXIMO, self.mana + ajustes.MANA_POR_SEGUNDO * dt)
        if self.pausa_stamina > 0:
            self.pausa_stamina -= dt
        else:
            self.stamina = min(ajustes.STAMINA_MAXIMA, self.stamina + ajustes.STAMINA_POR_SEGUNDO * dt)
        for marca in self.estela:
            marca[1] -= dt
        self.estela = [marca for marca in self.estela if marca[1] > 0]

        if self.dash_restante > 0:
            self.estela.append([self.posicion.copy(), ajustes.ESTELA_DURACION])
            # El último cuadro avanza solo lo que falta: el dash mide siempre igual.
            tiempo = min(dt, self.dash_restante)
            self.posicion += self.direccion_dash * ajustes.DASH_VELOCIDAD * tiempo
            self.dash_restante -= tiempo
            if self.dash_restante <= 0:
                self.velocidad = direccion * ajustes.VELOCIDAD
                self.espera_dash = ajustes.DASH_ESPERA
        else:
            self.espera_dash = max(0.0, self.espera_dash - dt)
            suavizado = 1 - math.exp(-ajustes.ACELERACION * dt)
            self.velocidad += (direccion * ajustes.VELOCIDAD - self.velocidad) * suavizado
            self.posicion += self.velocidad * dt

        mitad = ajustes.TAMANO_CUBO / 2
        self.posicion.x = max(mitad, min(ajustes.ANCHO - mitad, self.posicion.x))
        self.posicion.y = max(mitad, min(ajustes.ALTO - mitad, self.posicion.y))
        self.apuntar()

    def chocar(self, solido):
        """Saca al cubo de un rectángulo sólido por el lado más cercano."""
        mitad = ajustes.TAMANO_CUBO / 2
        izquierda = self.posicion.x + mitad - solido.left
        derecha = solido.right - (self.posicion.x - mitad)
        arriba = self.posicion.y + mitad - solido.top
        abajo = solido.bottom - (self.posicion.y - mitad)
        menor = min(izquierda, derecha, arriba, abajo)
        if menor <= 0:
            return  # no se tocan
        if menor == izquierda:
            self.posicion.x -= menor
        elif menor == derecha:
            self.posicion.x += menor
        elif menor == arriba:
            self.posicion.y -= menor
        else:
            self.posicion.y += menor

    def cruza_puerta(self, derecha):
        """True si toca el borde derecho (o izquierdo) a la altura de la puerta."""
        mitad = ajustes.TAMANO_CUBO / 2
        if not ajustes.PUERTA_ARRIBA < self.posicion.y < ajustes.PUERTA_ABAJO:
            return False
        if derecha:
            return self.posicion.x >= ajustes.ANCHO - mitad
        return self.posicion.x <= mitad

    # --- Dibujo ---

    def dibujar(self, pantalla):
        tamano = ajustes.TAMANO_CUBO
        for posicion, vida in self.estela:
            sombra = pygame.Surface((tamano, tamano))
            sombra.fill(ajustes.COLOR_CUBO)
            sombra.set_alpha(int(130 * vida / ajustes.ESTELA_DURACION))
            pantalla.blit(sombra, sombra.get_rect(center=posicion))

        if self.golpe_restante > 0:
            self._dibujar_golpe(pantalla)

        # Parpadea mientras está protegido.
        if self.invulnerable > 0 and int(self.invulnerable * 12) % 2:
            return
        if self.dash_restante > 0:
            color = ajustes.COLOR_DASH
        elif self.espera_dash > 0:
            color = ajustes.COLOR_ESPERA
        else:
            color = ajustes.COLOR_CUBO
        rect = pygame.Rect(0, 0, tamano, tamano)
        rect.center = self.posicion
        pygame.draw.rect(pantalla, color, rect, border_radius=6)
        # Marca que muestra hacia dónde apunta.
        marca = pygame.Rect(0, 0, 10, 10)
        marca.center = self.posicion + self.mirando * 12
        pygame.draw.rect(pantalla, ajustes.COLOR_FONDO, marca, border_radius=3)

    def _dibujar_golpe(self, pantalla):
        """Media luna: borde exterior de ida y borde interior de vuelta."""
        angulos = range(-ajustes.GOLPE_ANGULO, ajustes.GOLPE_ANGULO + 1, 10)
        puntos = []
        for angulo in angulos:
            puntos.append(self.posicion + self.direccion_golpe.rotate(angulo) * ajustes.GOLPE_ALCANCE)
        for angulo in reversed(angulos):
            grosor = 26 * math.cos(math.radians(angulo * 90 / ajustes.GOLPE_ANGULO))
            radio = ajustes.GOLPE_ALCANCE - grosor
            puntos.append(self.posicion + self.direccion_golpe.rotate(angulo) * radio)
        pygame.draw.polygon(pantalla, ajustes.COLOR_DASH, puntos)
