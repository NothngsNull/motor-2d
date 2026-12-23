# Motor 2D

Un cubo con dash, golpe y, si nació con ella, magia. Base para probar mecánicas.

## Ejecutar

Abre una terminal dentro de esta carpeta:

```
python -m pip install -r requirements.txt
python main.py
```

Si ya tienes instalado el `pygame` clásico, desinstálalo antes
(`python -m pip uninstall pygame`), porque choca con `pygame-ce`.

## Controles

| Tecla | Acción |
|---|---|
| WASD o flechas | Mover |
| Mouse | Apuntar el golpe y la magia |
| Dos toques rápidos a una dirección, o Shift izquierdo | Dash (no recibes daño mientras dura) |
| E o clic izquierdo | Golpe hacia el mouse |
| Q | Bola de energía hacia el mouse, si tienes magia |
| F | Hablar con un NPC cercano |
| Esc | Volver a ???; en ???, salir |

## Stamina y mana

El golpe y el dash gastan stamina, que se recupera al dejar de usarla un momento.
La bola de energía gasta mana, que se recupera lento. Si no alcanza, la barra se
pone roja y la acción no sale.

## Escenarios

- **???**: donde apareces al empezar y después de morir. Tiene el portal a Mundo
  y un altar de desarrollo que te da la magia al pisarlo.
- **Mundo**: apareces en la aldea, con casas y NPC. Al salir por la derecha llegas
  a las afueras, con oleadas de enemigos cada vez más grandes. Por la izquierda
  vuelves a la aldea, pero las oleadas empiezan de nuevo.

Cada muerte es un renacimiento: vuelves a ??? y se sortea otra vez si naces con
magia (15 %) o sin ella. Las muertes se cuentan hasta que cierras el juego.

## Archivos

- `ajustes.py`: todos los números y colores. Empieza a experimentar por aquí.
- `escenas.py`: escenarios, oleadas y pantalla de muerte.
- `cubo.py`: movimiento, dash, golpe, vida, stamina y mana.
- `enemigo.py`: el enemigo que te persigue.
- `npc.py`: los personajes de la aldea.
- `magia.py`: la bola de energía.
- `partida.py`: muertes, generación y magia.
- `motor.py`: ventana y bucle principal.
- `main.py`: arranca el juego.

Para agregar un escenario, crea en `escenas.py` una clase que herede de
`Escenario` y agrega un portal hacia ella en `Desconocido`.
