"""El motor: abre la ventana, lee eventos y repite actualizar -> dibujar.

No sabe nada del juego. Muestra una escena a la vez, y una escena es cualquier
objeto que tenga estos tres métodos:
    evento(evento)       una tecla o clic puntual
    actualizar(dt)       la lógica; dt = segundos desde el cuadro anterior
    dibujar(pantalla)    solo dibujo, sin lógica
"""

import pygame

import ajustes


class Motor:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(ajustes.TITULO)
        self.pantalla = pygame.display.set_mode((ajustes.ANCHO, ajustes.ALTO))
        self.reloj = pygame.time.Clock()
        self.escena = None
        self.activo = True

    def cambiar_escena(self, escena):
        self.escena = escena

    def salir(self):
        self.activo = False

    def ejecutar(self):
        while self.activo:
            # El límite evita saltos enormes si la ventana se congela un momento.
            dt = min(self.reloj.tick(ajustes.FPS) / 1000, 0.05)
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.salir()
                else:
                    self.escena.evento(evento)
            self.escena.actualizar(dt)
            self.escena.dibujar(self.pantalla)
            pygame.display.flip()
        pygame.quit()
