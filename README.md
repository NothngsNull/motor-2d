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
| F | Hablar, ver misiones, comprar o entrar a la casa, empezar una oleada |
| Esc | Volver a ??? (no durante una oleada); en ???, salir |

## Stamina y mana

El golpe y el dash gastan stamina, que se recupera al dejar de usarla un momento.
La bola de energía gasta mana, que se recupera lento. Si no alcanza, la barra se
pone roja y la acción no sale.

## Escenarios

- **???**: donde apareces al empezar y después de morir. Tiene el portal a Mundo
  y un altar de desarrollo que te da la magia al pisarlo.
- **Mundo**: apareces en la aldea, con casas y NPC. Al salir por la derecha llegas
  a las afueras, con oleadas de enemigos cada vez más grandes. La puerta para
  volver solo está abierta en la oleada 0 y al superar la 5, 10, 15... Al regresar
  sigues desde ese descanso. Si mueres, vuelves a la oleada 0.
- **Jefe**: aparece cada 10 oleadas. Cuando se llena el círculo rojo, mata de un
  golpe a quien esté dentro. Sal del círculo o crúzalo con un dash.
- **Hogar**: se desbloquea al comprar la casa en venta de la aldea.

## Misiones y dinero

El tablero de la aldea muestra las misiones. Todas están activas, pagan solas al
completarse y se repiten. Las monedas, la casa y las misiones se conservan al morir.

Cada muerte es un renacimiento: vuelves a ??? y se sortea otra vez si naces con
magia (15 %), con mana dormido (50 %) o sin mana (35 %).

La vidente de la aldea te dice cómo naciste. Si tu mana está dormido, puede
despertarlo por 150 monedas. También puede despertar solo (25 %) cuando quedas con
1 de vida.

## Guardado

La partida se guarda sola en `guardado.json`, en esta carpeta: al cambiar de lugar,
al llegar a un descanso, al comprar, al morir y al cerrar el juego. Siempre
apareces en ???. Para empezar de cero, cierra el juego y borra ese archivo.

## Archivos

- `ajustes.py`: todos los números y colores. Empieza a experimentar por aquí.
- `escenas.py`: escenarios, oleadas, tablero y pantalla de muerte.
- `cubo.py`: movimiento, dash, golpe, vida, stamina y mana.
- `enemigo.py`: el enemigo común y el jefe.
- `misiones.py`: la lista de misiones y sus premios.
- `npc.py`: los personajes y lugares de la aldea.
- `magia.py`: la bola de energía.
- `partida.py`: el progreso y su guardado: muertes, magia, monedas, casa y oleada alcanzada.
- `motor.py`: ventana y bucle principal.
- `main.py`: arranca el juego.

Para agregar un escenario, crea en `escenas.py` una clase que herede de
`Escenario` y agrega un portal hacia ella en `Desconocido`.
