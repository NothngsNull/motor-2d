"""Las pantallas del juego: los escenarios. Camino: ??? -> Aldea -> Afueras.

La casa que se compra en la aldea lleva al Hogar."""

import random
from functools import lru_cache

import pygame

import ajustes
from cubo import Cubo
from enemigo import Enemigo, Jefe, separar
from magia import BolaEnergia
from npc import Lugar, Npc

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

    ALTURA_MONEDAS = 24
    ALTURA_MENSAJE = 130

    def __init__(self, motor, partida):
        self.motor = motor
        self.partida = partida
        self.cubo = Cubo(ajustes.ANCHO / 2, ajustes.ALTO / 2)
        self.bolas = []
        self.espera_energia = 0.0
        self.mensaje = ""
        self.color_mensaje = ajustes.COLOR_TEXTO
        partida.guardar()  # se guarda cada vez que cambias de lugar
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

    def anunciar(self, mensaje, color=ajustes.COLOR_TEXTO):
        self.mensaje = mensaje
        self.color_mensaje = color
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
            ancho, alto = fuente(44).size(self.mensaje)
            fondo = pygame.Rect(0, 0, ancho + 40, alto + 20)
            fondo.center = (ajustes.ANCHO / 2, self.ALTURA_MENSAJE)
            pygame.draw.rect(pantalla, ajustes.COLOR_VACIO, fondo, border_radius=8)
            texto(pantalla, self.mensaje, 44, self.ALTURA_MENSAJE, self.color_mensaje)

    def _dibujar_barras(self, pantalla):
        """Monedas a la izquierda; stamina y, si hay magia, mana a la derecha."""
        cubo = self.cubo
        pygame.draw.circle(pantalla, ajustes.COLOR_MONEDA, (29, self.ALTURA_MONEDAS), 8)
        imagen = fuente(26).render(str(self.partida.monedas), True, ajustes.COLOR_TEXTO)
        pantalla.blit(imagen, imagen.get_rect(midleft=(44, self.ALTURA_MONEDAS)))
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
            self.anunciar("¡Has despertado magia!", ajustes.COLOR_ENERGIA)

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
            self.partida.despertar_magia()
            self.anunciar("¡Has despertado magia!", ajustes.COLOR_ENERGIA)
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

    ALTURA_MENSAJE = 345  # más abajo, para no tapar la casa en venta
    CASAS = [
        pygame.Rect(110, 60, 170, 120),
        pygame.Rect(400, 60, 160, 115),
        pygame.Rect(690, 60, 170, 120),
        pygame.Rect(120, 375, 180, 115),
        pygame.Rect(480, 375, 170, 115),
    ]

    CASA_EN_VENTA = CASAS[1]
    DESDE_PORTAL = (80, 270)
    DESDE_AFUERAS = (ajustes.ANCHO - 90, 270)
    DESDE_CASA = (480, 215)

    def __init__(self, motor, partida, entrada=DESDE_PORTAL):
        super().__init__(motor, partida)
        self.cubo.posicion.update(entrada)
        self.tablero = Lugar(pygame.Rect(840, 385, 70, 46))
        self.tablero_abierto = False
        puerta = pygame.Rect(0, 0, 28, 38)
        puerta.midbottom = self.CASA_EN_VENTA.midbottom
        self.casa = Lugar(puerta)
        self.vidente = Npc(760, 400, ajustes.COLOR_ENERGIA, nombre="Vidente")
        # Para darle una frase propia a un NPC: Npc(x, y, color, "Hola")
        self.npcs = [
            Npc(340, 190, (240, 200, 90)),
            Npc(215, 310, (120, 210, 140)),
            Npc(620, 185, (240, 150, 190)),
            Npc(395, 400, (235, 150, 90)),
            self.vidente,
        ]
        self.hablando = None

    def _cercano(self):
        """El NPC o lugar más próximo, si está al alcance."""
        opciones = self.npcs + [self.tablero, self.casa]
        cercano = min(opciones, key=lambda cosa: cosa.posicion.distance_to(self.cubo.posicion))
        if cercano.posicion.distance_to(self.cubo.posicion) < ajustes.DISTANCIA_HABLAR:
            return cercano
        return None

    def evento(self, evento):
        if self.tablero_abierto:
            if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_f, pygame.K_ESCAPE):
                self.tablero_abierto = False
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_f:
            self._interactuar()
        else:
            super().evento(evento)

    def _interactuar(self):
        cercano = self._cercano()
        if self.hablando:
            if self.hablando is self.vidente and self.partida.mana_dormido:
                self._pagar_despertar()
            self.hablando = None
        elif cercano is self.tablero:
            self.tablero_abierto = True
        elif cercano is self.casa:
            self._usar_casa()
        else:
            self.hablando = cercano

    def _pagar_despertar(self):
        faltan = ajustes.PRECIO_DESPERTAR - self.partida.monedas
        if faltan > 0:
            self.anunciar(f"Te faltan {faltan} monedas")
            return
        self.partida.monedas -= ajustes.PRECIO_DESPERTAR
        self.partida.despertar_magia()
        self.partida.guardar()
        self.anunciar("¡Has despertado magia!", ajustes.COLOR_ENERGIA)

    def _dialogo_vidente(self):
        if self.partida.magia:
            return "Tu mana ya está despierto"
        if self.partida.mana_dormido:
            return f"Tienes mana dormido. F: despertarlo ({ajustes.PRECIO_DESPERTAR} monedas)"
        return "No naciste con mana"

    def _usar_casa(self):
        faltan = ajustes.PRECIO_CASA - self.partida.monedas
        if self.partida.casa:
            self.motor.cambiar_escena(Hogar(self.motor, self.partida))
        elif faltan > 0:
            self.anunciar(f"Te faltan {faltan} monedas")
        else:
            self.partida.monedas -= ajustes.PRECIO_CASA
            self.partida.casa = True
            self.partida.guardar()
            self.anunciar("¡Hogar desbloqueado!", ajustes.COLOR_MONEDA)

    def actualizar(self, dt):
        if self.tablero_abierto:
            return
        super().actualizar(dt)
        solidos = self.CASAS + [npc.zona for npc in self.npcs] + [self.tablero.zona]
        for solido in solidos:
            self.cubo.chocar(solido)
        self.bolas = [bola for bola in self.bolas if not any(s.collidepoint(bola.posicion) for s in solidos)]
        if self.hablando is not self._cercano():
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
        letrero = "Tu casa" if self.partida.casa else f"En venta: {ajustes.PRECIO_CASA}"
        venta = self.CASA_EN_VENTA
        texto(pantalla, letrero, 24, venta.top + 18, ajustes.COLOR_MONEDA, venta.centerx)
        tablero = self.tablero.zona
        pygame.draw.rect(pantalla, ajustes.COLOR_MADERA, tablero, border_radius=4)
        for i in range(3):
            pygame.draw.rect(pantalla, ajustes.COLOR_TEXTO, (tablero.x + 8 + i * 19, tablero.y + 10, 15, 22))
        texto(pantalla, "Misiones", 24, tablero.top - 14, x=tablero.centerx)
        for npc in self.npcs:
            npc.dibujar(pantalla)
            if npc.nombre:
                texto(pantalla, npc.nombre, 24, npc.zona.top - 12, x=npc.posicion.x)

    def dibujar(self, pantalla):
        super().dibujar(pantalla)
        texto(pantalla, "Aldea", 30, 32)
        texto(pantalla, "Salida", 26, ajustes.PUERTA_ARRIBA - 4, x=ajustes.ANCHO - 48)
        if self.tablero_abierto:
            self._dibujar_tablero(pantalla)
            return
        cercano = self._cercano()
        if cercano:
            self._dibujar_globo(pantalla, cercano, self._mensaje_de(cercano))

    def _mensaje_de(self, cosa):
        if cosa is self.hablando:
            return self._dialogo_vidente() if cosa is self.vidente else cosa.dialogo
        if cosa is self.tablero:
            return "F: ver misiones"
        if cosa is self.casa:
            return "F: entrar" if self.partida.casa else "F: comprar"
        return "F: hablar"

    def _dibujar_globo(self, pantalla, cosa, mensaje):
        ancho, alto = fuente(26).size(mensaje)
        globo = pygame.Rect(0, 0, ancho + 24, alto + 14)
        globo.midbottom = (cosa.posicion.x, cosa.zona.top - 8)
        globo.right = min(globo.right, ajustes.ANCHO - 12)
        pygame.draw.rect(pantalla, ajustes.COLOR_FONDO, globo, border_radius=8)
        texto(pantalla, mensaje, 26, globo.centery, x=globo.centerx)

    def _dibujar_tablero(self, pantalla):
        panel = pygame.Rect(0, 0, 640, 390)
        panel.center = pantalla.get_rect().center
        pygame.draw.rect(pantalla, ajustes.COLOR_MADERA, panel, border_radius=10)
        pygame.draw.rect(pantalla, ajustes.COLOR_FONDO, panel.inflate(-24, -24), border_radius=6)
        texto(pantalla, "Tablero de misiones", 40, panel.top + 48)
        for i, mision in enumerate(self.partida.misiones):
            y = panel.top + 110 + i * 78
            izquierda, derecha = panel.left + 45, panel.right - 45
            imagen = fuente(30).render(mision.nombre, True, ajustes.COLOR_TEXTO)
            pantalla.blit(imagen, (izquierda, y - 12))
            imagen = fuente(28).render(f"{mision.premio} monedas", True, ajustes.COLOR_MONEDA)
            pantalla.blit(imagen, imagen.get_rect(topright=(derecha, y - 12)))
            barra = pygame.Rect(izquierda, y + 18, 380, 12)
            pygame.draw.rect(pantalla, ajustes.COLOR_GRILLA, barra)
            lleno = barra.width * mision.progreso / mision.meta
            pygame.draw.rect(pantalla, ajustes.COLOR_STAMINA, (barra.x, barra.y, lleno, barra.height))
            estado = f"{mision.progreso}/{mision.meta}   Hechas: {mision.veces}"
            imagen = fuente(24).render(estado, True, ajustes.COLOR_TEXTO_SUAVE)
            pantalla.blit(imagen, imagen.get_rect(midright=(derecha, barra.centery)))
        texto(pantalla, "F para cerrar", 24, panel.bottom - 36, ajustes.COLOR_TEXTO_SUAVE)


class Hogar(Escenario):
    """El interior de la casa comprada."""

    CAMA = pygame.Rect(90, 80, 110, 170)
    MESA = pygame.Rect(690, 110, 150, 90)
    SALIDA = pygame.Rect(430, 496, 100, 44)

    def actualizar(self, dt):
        super().actualizar(dt)
        for mueble in (self.CAMA, self.MESA):
            self.cubo.chocar(mueble)
        if self.SALIDA.collidepoint(self.cubo.posicion):
            self.motor.cambiar_escena(Aldea(self.motor, self.partida, Aldea.DESDE_CASA))

    def dibujar_fondo(self, pantalla):
        pantalla.fill(ajustes.COLOR_MADERA)
        for y in range(0, ajustes.ALTO, 45):
            pygame.draw.line(pantalla, ajustes.COLOR_CAMINO, (0, y), (ajustes.ANCHO, y), 2)
        pygame.draw.rect(pantalla, ajustes.COLOR_CERCA, pantalla.get_rect(), 10)
        pygame.draw.ellipse(pantalla, ajustes.COLOR_TECHO, (340, 190, 280, 160))
        pygame.draw.rect(pantalla, ajustes.COLOR_CUBO, self.CAMA, border_radius=8)
        pygame.draw.rect(pantalla, ajustes.COLOR_TEXTO, (105, 92, 80, 40), border_radius=8)
        pygame.draw.rect(pantalla, ajustes.COLOR_CASA, self.MESA, border_radius=8)
        pygame.draw.rect(pantalla, ajustes.COLOR_PASTO, self.SALIDA)
        texto(pantalla, "Salida", 26, self.SALIDA.top - 16)
        texto(pantalla, "Hogar", 30, 32)


class Afueras(Escenario):
    """Fuera de la aldea: oleadas cada vez más grandes y un jefe cada 10.

    La puerta a la aldea solo se abre en la oleada 0 y al superar la 5, 10, 15...
    """

    ALTURA_MONEDAS = 56

    def __init__(self, motor, partida):
        super().__init__(motor, partida)
        self.cubo.posicion.x = 90
        self.enemigos = []
        self.oleada = partida.oleada
        self.en_pausa = True  # con la puerta abierta, esperando que empieces
        self.por_aparecer = 0
        self.espera_enemigo = 0.0
        self.descanso = 0.0
        self.muerto = False

    def _es_de_jefe(self, oleada):
        return oleada % ajustes.OLEADAS_POR_JEFE == 0

    def _siguiente_oleada(self):
        self.en_pausa = False
        self.oleada += 1
        self.descanso = ajustes.DESCANSO_ENTRE_OLEADAS
        if self._es_de_jefe(self.oleada):
            self.por_aparecer = 1
            self.anunciar("¡Viene un jefe!", ajustes.COLOR_ENEMIGO)
            return
        self.por_aparecer = ajustes.ENEMIGOS_PRIMERA_OLEADA + ajustes.ENEMIGOS_POR_OLEADA * (self.oleada - 1)

    def _terminar_oleada(self):
        if self.oleada % ajustes.OLEADAS_POR_DESCANSO == 0:
            self.en_pausa = True
            self.partida.oleada = self.oleada
            self.partida.guardar()
        else:
            self._siguiente_oleada()

    def evento(self, evento):
        tecla = evento.key if evento.type == pygame.KEYDOWN else None
        if self.muerto:
            if tecla in CONFIRMAR or tecla == pygame.K_ESCAPE:
                self.motor.cambiar_escena(Desconocido(self.motor, self.partida))
        elif tecla == pygame.K_f and self.en_pausa:
            self._siguiente_oleada()
        elif tecla == pygame.K_ESCAPE and not self.en_pausa:
            self.anunciar("No puedes huir de una oleada")
        else:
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
        vida_antes = self.cubo.vida
        for enemigo in self.enemigos:
            enemigo.atacar(self.cubo)
        if self.cubo.vida == 1 and vida_antes > 1:
            self._intentar_despertar()
        if self.cubo.vida <= 0:
            self._morir()
        elif self.en_pausa and self.cubo.cruza_puerta(derecha=False):
            self.motor.cambiar_escena(Aldea(self.motor, self.partida, Aldea.DESDE_AFUERAS))

    def _actualizar_oleada(self, dt):
        if self.en_pausa:
            return
        if self.descanso > 0:
            self.descanso -= dt
        elif self.por_aparecer > 0:
            self.espera_enemigo -= dt
            if self.espera_enemigo <= 0:
                clase = Jefe if self._es_de_jefe(self.oleada) else Enemigo
                self.enemigos.append(clase(self.oleada))
                self.por_aparecer -= 1
                self.espera_enemigo = ajustes.TIEMPO_ENTRE_ENEMIGOS
        elif not self.enemigos:
            self._terminar_oleada()

    def _resolver_ataques(self):
        for enemigo in self.enemigos:
            if self.cubo.golpe_alcanza(enemigo):
                enemigo.recibir_dano(ajustes.GOLPE_DANO, self.cubo.direccion_golpe)
            for bola in self.bolas:
                if bola.activa and enemigo.vida > 0 and bola.toca(enemigo):
                    enemigo.recibir_dano(ajustes.ENERGIA_DANO, bola.direccion)
                    bola.activa = False
        ganadas = sum(self.partida.registrar_derrota(e.tipo) for e in self.enemigos if e.vida <= 0)
        if ganadas:
            self.anunciar(f"Misión cumplida: +{ganadas} monedas", ajustes.COLOR_MONEDA)
        self.enemigos = [enemigo for enemigo in self.enemigos if enemigo.vida > 0]
        self.bolas = [bola for bola in self.bolas if bola.activa]

    def _intentar_despertar(self):
        """A punto de morir, el mana dormido puede despertar."""
        if self.partida.mana_dormido and random.random() < ajustes.PROBABILIDAD_DESPERTAR:
            self.partida.despertar_magia()
            self.anunciar("¡Has despertado magia!", ajustes.COLOR_ENERGIA)

    def _morir(self):
        self.muerto = True
        self.partida.muertes += 1
        # Se renace aquí mismo para que cerrar el juego no evite la muerte.
        self.partida.nacer()
        self.partida.guardar()

    def _dibujar_barras(self, pantalla):
        if not self.muerto:  # la barra de mana delataría cómo renaciste
            super()._dibujar_barras(pantalla)

    def dibujar_fondo(self, pantalla):
        pantalla.fill(ajustes.COLOR_FONDO)
        for x in range(0, ajustes.ANCHO, 40):
            pygame.draw.line(pantalla, ajustes.COLOR_GRILLA, (x, 0), (x, ajustes.ALTO))
        for y in range(0, ajustes.ALTO, 40):
            pygame.draw.line(pantalla, ajustes.COLOR_GRILLA, (0, y), (ajustes.ANCHO, y))
        alto_puerta = ajustes.PUERTA_ABAJO - ajustes.PUERTA_ARRIBA
        color = ajustes.COLOR_CAMINO if self.en_pausa else ajustes.COLOR_CERCA
        pygame.draw.rect(pantalla, color, (0, ajustes.PUERTA_ARRIBA, 10, alto_puerta))
        for enemigo in self.enemigos:
            enemigo.dibujar(pantalla)

    def dibujar(self, pantalla):
        super().dibujar(pantalla)
        for i in range(ajustes.VIDA_CUBO):
            color = ajustes.COLOR_ENEMIGO if i < self.cubo.vida else ajustes.COLOR_GRILLA
            pygame.draw.rect(pantalla, color, (20 + i * 28, 20, 20, 20), border_radius=4)
        texto(pantalla, f"Oleada {self.oleada}", 30, 30)
        letrero = "Aldea" if self.en_pausa else "Cerrado"
        texto(pantalla, letrero, 26, ajustes.PUERTA_ARRIBA - 16, x=48)
        if self.en_pausa:
            aviso = " (JEFE)" if self._es_de_jefe(self.oleada + 1) else ""
            texto(pantalla, f"F: empezar oleada {self.oleada + 1}{aviso}", 32, 440)
        for enemigo in self.enemigos:
            if isinstance(enemigo, Jefe):
                self._dibujar_vida_jefe(pantalla, enemigo)
        if self.muerto:
            self._dibujar_muerte(pantalla)

    def _dibujar_vida_jefe(self, pantalla, jefe):
        barra = pygame.Rect(230, ajustes.ALTO - 32, 500, 16)
        pygame.draw.rect(pantalla, ajustes.COLOR_VACIO, barra)
        lleno = barra.width * jefe.vida / jefe.vida_maxima
        pygame.draw.rect(pantalla, ajustes.COLOR_ENEMIGO, (barra.x, barra.y, lleno, barra.height))
        pygame.draw.rect(pantalla, ajustes.COLOR_TEXTO_SUAVE, barra, 1)
        texto(pantalla, "JEFE", 26, barra.top - 14)

    def _dibujar_muerte(self, pantalla):
        velo = pygame.Surface(pantalla.get_size())
        velo.set_alpha(200)
        pantalla.blit(velo, (0, 0))
        texto(pantalla, "Has muerto", 80, 170, ajustes.COLOR_ENEMIGO)
        texto(pantalla, f"Muertes: {self.partida.muertes}", 44, 255)
        texto(pantalla, f"Generación: {self.partida.generacion}", 44, 305)
        texto(pantalla, "Enter para volver a ???", 28, 400, ajustes.COLOR_TEXTO_SUAVE)
