"""Punto de entrada: python main.py"""

from escenas import Desconocido
from motor import Motor
from partida import Partida


def main():
    motor = Motor()
    motor.cambiar_escena(Desconocido(motor, Partida()))
    motor.ejecutar()


if __name__ == "__main__":
    main()
