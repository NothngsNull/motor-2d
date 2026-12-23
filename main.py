"""Punto de entrada: python main.py"""

from escenas import Desconocido
from motor import Motor
from partida import Partida


def main():
    motor = Motor()
    partida = Partida.cargar()
    motor.cambiar_escena(Desconocido(motor, partida, recien_nacido=partida.nueva))
    try:
        motor.ejecutar()
    finally:
        partida.guardar()


if __name__ == "__main__":
    main()
