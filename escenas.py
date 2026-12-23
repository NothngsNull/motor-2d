"""Las pantallas del juego: los escenarios. Camino: ??? -> Aldea -> Afueras."""

from functools import lru_cache

import pygame

import ajustes
from cubo import Cubo
from enemigo import Enemigo, separar
from magia import BolaEnergia
from npc import Npc

CONFIRMAR = (pygame.K_RETURN, pygame.K_KP_ENTER)


@lru_cache
def fuente(tamano):
    return pygame.font.Font(None, tamano)


def texto(pantalla, mensaje, tamano, y, color=ajustes.COLOR_TEXTO, x=ajustes.ANCHO / 2):
    """Escribe centrado en (x, y)."""
    imagen = fuente(tamano).render(mensaje, True, color)
    pantalla.blit(imagen, imagen.get_rect(center=(x, y)))


class Escenario:
    """Lo común a todos los escenarios: el cubo, la magia y los mensajes."""

    def __init__(self, motor, partida):
        self.motor = motor
        self.partida = partida
        self.cubo = Cubo(ajustes.ANCHO / 2, ajustes.ALTO / 2)
        self.bolas = []
        self.espera_energia = 0.0
        self.mensaje = ""
        self.mensaje_restante = 0.0

    def evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self.motor.cambiar_escena(Desconocido(self.motor, self.partida, recien_nacido=False))
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_q:
            self.disparar()
        else:
            self.cubo.evento(evento)

    def disparar(self):
        if not self.partida.magia or self.espera_energia > 0:
            return
        if self.cubo.gastar_mana(ajustes.COSTO_ENERGIA):
            self.cubo.apuntar()
            self.bolas.append(BolaEnergia(self.cubo.posicion, self.cubo.mirando))
            self.espera_energia = ajustes.ENERGIA_ESPERA

    def anunciar(self, mensaje):
        self.mensaje = mensaje
        self.mensaje_restante = ajustes.MENSAJE_DURACION

    def actualizar(self, dt):
        self.espera_energia = max(0.0, self.espera_energia - dt)
        self.mensaje_restante = max(0.0, self.mensaje_restante - dt)
        self.cubo.actualizar(dt)
        for bola in self.bolas:
            bola.actualizar(dt)
        self.bolas = [bola for bola in self.bolas if bola.activa]

    def dibujar_fondo(self, pantalla):
        pantalla.fill(ajustes.COLOR_FONDO)

    def dibujar(self, pantalla):
        self.dibujar_fondo(pantalla)
        for bola in self.bolas:
            bola.dibujar(pantalla)
        self.cubo.dibujar(pantalla)
        self._dibujar_barras(pantalla)
        if self.mensaje_restante > 0:
            texto(pantalla, self.mensaje, 48, 130, ajustes.COLOR_ENERGIA)

    def _dibujar_barras(self, pantalla):
        """Stamina y, si hay magia, mana. Arriba a la derecha."""
        cubo = self.cubo
        color = ajustes.COLOR_ENEMIGO if cubo.aviso_stamina > 0 else ajustes.COLOR_STAMINA
        self._dibujar_barra(pantalla, 18, "Stamina", cubo.stamina / ajustes.STAMINA_MAXIMA, color)
        if self.partida.magia:
            color = ajustes.COLOR_ENEMIGO if cubo.aviso_mana > 0 else ajustes.COLOR_MANA
            self._dibujar_barra(pantalla, 38, "Mana (Q)", cubo.mana / ajustes.MANA_MAXIMO, color)

    def _dibujar_barra(self, pantalla, y, nombre, lleno, color):
        barra = pygame.Rect(ajustes.ANCHO - 180, y, 160, 12)
        pygame.draw.rect(pantalla, ajustes.COLOR_FONDO, barra)
        pygame.draw.rect(pantalla, color, (barra.x, y, barra.width * lleno, barra.height))
        pygame.draw.rect(pantalla, ajustes.COLOR_TEXTO_SUAVE, barra, 1)
        imagen = fuente(22).render(nombre, True, ajustes.COLOR_TEXTO)
        pantalla.blit(imagen, imagen.get_rect(midright=(barra.x - 8, barra.centery)))


class Desconocido(Escenario):
    """El escenario "???": aquí apareces al empezar y después de morir."""

    def __init__(self, motor, partida, recien_nacido=True):
        super().__init__(motor, partida)
        if recien_nacido and partida.magia:
            self.anunciar("¡Has despertado magia!")

    def evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self.motor.salir()
        else:
            super().evento(evento)

    def _pisa(self, lugar):
        return self.cubo.posicion.distance_to(lugar) < ajustes.LUGAR_RADIO

    def actualizar(self, dt):
        super().actualizar(dt)
        if not self.partida.magia and self._pisa(ajustes.ALTAR_MAGIA):
            self.partida.magia = True
            self.anunciar("¡Has despertado magia!")
        if self._pisa(ajustes.PORTAL_MUNDO):
            self.motor.cambiar_escena(Aldea(self.motor, self.partida))

    def dibujar_fondo(self, pantalla):
        pantalla.fill(ajustes.COLOR_VACIO)
        texto(pantalla, "???", 200, ajustes.ALTO / 2, (20, 20, 29))
        self._dibujar_lugar(pantalla, ajustes.PORTAL_MUNDO, "Mundo", ajustes.COLOR_CUBO)
        if not self.partida.magia:
            self._dibujar_lugar(pantalla, ajustes.ALTAR_MAGIA, "Magia (desarrollo)", ajustes.COLOR_ENERGIA)
        ayuda = "WASD: mover   Doble toque o Shift: dash   Clic o E: golpe   Esc: salir"
        texto(pantalla, ayuda, 24, ajustes.ALTO - 80, ajustes.COLOR_TEXTO_SUAVE)

    def _dibujar_lugar(self, pantalla, lugar, nombre, color):
        x, y = lugar
        pygame.draw.circle(pantalla, color, lugar, ajustes.LUGAR_RADIO, 4)
        pygame.draw.circle(pantalla, color, lugar, ajustes.LUGAR_RADIO // 3)
        texto(pantalla, nombre, 28, y - ajustes.LUGAR_RADIO - 22, color, x)


class Aldea(Escenario):
    """Primera parte de Mundo: zona tranquila con casas y NPC."""

    CASAS = [
        pygame.Rect(110, 60, 170, 120),
        pygame.Rect(400, 60, 160, 115),
        pygame.Rect(690, 60, 170, 120),
        pygame.Rect(120, 375, 180, 115),
        pygame.Rect(480, 375, 170, 115),
    ]

    def __init__(self, motor, partida, desde_afueras=False):
        super().__init__(motor, partida)
        self.cubo.posicion.x = ajustes.ANCHO - 90 if desde_afueras else 80
        # Para darle una frase propia a un NPC: Npc(x, y, color, "Hola")
        self.npcs = [
            Npc(340, 190, (240, 200, 90)),
            Npc(215, 310, (120, 210, 140)),
            Npc(620, 185, (240, 150, 190)),
            Npc(395, 400, (235, 150, 90)),
            Npc(760, 400, (170, 180, 240)),
        ]
        self.hablando = None

    def _npc_cercano(self):
        cercano = min(self.npcs, key=lambda npc: npc.posicion.distance_to(self.cubo.posicion))
        if cercano.posicion.distance_to(self.cubo.posicion) < ajustes.DISTANCIA_HABLAR:
            return cercano
        return None

    def evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_f:
            self.hablando = None if self.hablando else self._npc_cercano()
        else:
            super().evento(evento)

    def actualizar(self, dt):
        super().actualizar(dt)
        solidos = self.CASAS + [npc.zona for npc in self.npcs]
        for solido in solidos:
            self.cubo.chocar(solido)
        self.bolas = [bola for bola in self.bolas if not any(s.collidepoint(bola.posicion) for s in solidos)]
        if self.hablando is not self._npc_cercano():
            self.hablando = None  # te alejaste
        if self.cubo.cruza_puerta(derecha=True):
            self.motor.cambiar_escena(Afueras(self.motor, self.partida))

    def dibujar_fondo(self, pantalla):
        pantalla.fill(ajustes.COLOR_PASTO)
        alto_puerta = ajustes.PUERTA_ABAJO - ajustes.PUERTA_ARRIBA
        camino = pygame.Rect(0, ajustes.PUERTA_ARRIBA + 20, ajustes.ANCHO, alto_puerta - 40)
        pygame.draw.rect(pantalla, ajustes.COLOR_CAMINO, camino)
        # Cerca alrededor, con la salida abierta a la derecha.
        pygame.draw.rect(pantalla, ajustes.COLOR_CERCA, pantalla.get_rect(), 10)
        salida = pygame.Rect(ajustes.ANCHO - 10, ajustes.PUERTA_ARRIBA, 10, alto_puerta)
        pygame.draw.rect(pantalla, ajustes.COLOR_CAMINO, salida)
        for casa in self.CASAS:
            pygame.draw.rect(pantalla, ajustes.COLOR_CASA, casa, border_radius=4)
            techo = pygame.Rect(casa.x, casa.y, casa.width, casa.height // 2)
            pygame.draw.rect(pantalla, ajustes.COLOR_TECHO, techo, border_radius=4)
            puerta = pygame.Rect(0, 0, 28, 38)
            puerta.midbottom = casa.midbottom
            pygame.draw.rect(pantalla, ajustes.COLOR_CERCA, puerta)
        for npc in self.npcs:
            npc.dibujar(pantalla)

    def dibujar(self, pantalla):
        super().dibujar(pantalla)
        texto(pantalla, "Aldea", 30, 32)
        texto(pantalla, "Salida", 26, ajustes.PUERTA_ARRIBA - 4, x=ajustes.ANCHO - 48)
        npc = self.hablando or self._npc_cercano()
        if npc:
            mensaje = npc.dialogo if self.hablando else "F: hablar"
            self._dibujar_globo(pantalla, npc, mensaje)

    def _dibujar_globo(self, pantalla, npc, mensaje):
        ancho, alto = fuente(26).size(mensaje)
        globo = pygame.Rect(0, 0, ancho + 24, alto + 14)
        globo.midbottom = (npc.posicion.x, npc.zona.top - 8)
        pygame.draw.rect(pantalla, ajustes.COLOR_FONDO, globo, border_radius=8)
        texto(pantalla, mensaje, 26, globo.centery, x=globo.centerx)


class Afueras(Escenario):
    """Fuera de la aldea: oleadas de enemigos, cada una más grande que la anterior."""

    def __init__(self, motor, partida):
        super().__init__(motor, partida)
        self.cubo.posicion.x = 90
        self.enemigos = []
        self.oleada = 0
        self.por_aparecer = 0
        self.espera_enemigo = 0.0
        self.descanso = 0.0
        self.muerto = False
        self._siguiente_oleada()

    def _siguiente_oleada(self):
        self.oleada += 1
        self.por_aparecer = ajustes.ENEMIGOS_PRIMERA_OLEADA + ajustes.ENEMIGOS_POR_OLEADA * (self.oleada - 1)
        self.descanso = ajustes.DESCANSO_ENTRE_OLEADAS

    def evento(self, evento):
        if self.muerto and evento.type == pygame.KEYDOWN and evento.key in CONFIRMAR:
            self.partida.nacer()
            self.motor.cambiar_escena(Desconocido(self.motor, self.partida))
        elif not self.muerto or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE):
            super().evento(evento)

    def actualizar(self, dt):
        if self.muerto:
            return
        super().actualizar(dt)
        self._actualizar_oleada(dt)
        for enemigo in self.enemigos:
            enemigo.actualizar(dt, self.cubo.posicion)
        separar(self.enemigos)
        self._resolver_ataques()
        if any(enemigo.toca(self.cubo) for enemigo in self.enemigos):
            self.cubo.recibir_dano()
        if self.cubo.vida <= 0:
            self._morir()
        elif self.cubo.cruza_puerta(derecha=False):
            self.motor.cambiar_escena(Aldea(self.motor, self.partida, desde_afueras=True))

    def _actualizar_oleada(self, dt):
        if self.descanso > 0:
            self.descanso -= dt
        elif self.por_aparecer > 0:
            self.espera_enemigo -= dt
            if self.espera_enemigo <= 0:
                self.enemigos.append(Enemigo(self.oleada))
                self.por_aparecer -= 1
                self.espera_enemigo = ajustes.TIEMPO_ENTRE_ENEMIGOS
        elif not self.enemigos:
            self._siguiente_oleada()

    def _resolver_ataques(self):
        for enemigo in self.enemigos:
            if self.cubo.golpe_alcanza(enemigo):
                enemigo.recibir_dano(ajustes.GOLPE_DANO, self.cubo.direccion_golpe)
            for bola in self.bolas:
                if bola.activa and enemigo.vida > 0 and bola.toca(enemigo):
                    enemigo.recibir_dano(ajustes.ENERGIA_DANO, bola.direccion)
                    bola.activa = False
        self.enemigos = [enemigo for enemigo in self.enemigos if enemigo.vida > 0]
        self.bolas = [bola for bola in self.bolas if bola.activa]

    def _morir(self):
        self.muerto = True
        self.partida.muertes += 1

    def dibujar_fondo(self, pantalla):
        pantalla.fill(ajustes.COLOR_FONDO)
        for x in range(0, ajustes.ANCHO, 40):
            pygame.draw.line(pantalla, ajustes.COLOR_GRILLA, (x, 0), (x, ajustes.ALTO))
        for y in range(0, ajustes.ALTO, 40):
            pygame.draw.line(pantalla, ajustes.COLOR_GRILLA, (0, y), (ajustes.ANCHO, y))
        alto_puerta = ajustes.PUERTA_ABAJO - ajustes.PUERTA_ARRIBA
        pygame.draw.rect(pantalla, ajustes.COLOR_CAMINO, (0, ajustes.PUERTA_ARRIBA, 10, alto_puerta))
        for enemigo in self.enemigos:
            enemigo.dibujar(pantalla)

    def dibujar(self, pantalla):
        super().dibujar(pantalla)
        for i in range(ajustes.VIDA_CUBO):
            color = ajustes.COLOR_ENEMIGO if i < self.cubo.vida else ajustes.COLOR_GRILLA
            pygame.draw.rect(pantalla, color, (20 + i * 28, 20, 20, 20), border_radius=4)
        texto(pantalla, f"Oleada {self.oleada}", 30, 30)
        texto(pantalla, "Aldea", 26, ajustes.PUERTA_ARRIBA - 16, x=40)
        if self.muerto:
            self._dibujar_muerte(pantalla)

    def _dibujar_muerte(self, pantalla):
        velo = pygame.Surface(pantalla.get_size())
        velo.set_alpha(200)
        pantalla.blit(velo, (0, 0))
        texto(pantalla, "Has muerto", 80, 170, ajustes.COLOR_ENEMIGO)
        texto(pantalla, f"Muertes: {self.partida.muertes}", 44, 255)
        texto(pantalla, f"Generación: {self.partida.generacion}", 44, 305)
        texto(pantalla, "Enter para volver a ???", 28, 400, ajustes.COLOR_TEXTO_SUAVE)
