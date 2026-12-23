"""Todos los valores para experimentar. Cambia números aquí y vuelve a ejecutar."""

# Ventana
ANCHO = 960
ALTO = 540
FPS = 60
TITULO = "Motor 2D"

# Cubo (distancias en píxeles, tiempos en segundos)
TAMANO_CUBO = 40
VELOCIDAD = 320
ACELERACION = 14  # más alto = responde más rápido; más bajo = resbala más
VIDA_CUBO = 5
INVULNERABLE = 1.0  # segundos de protección después de recibir daño

# Stamina: la gastan el golpe y el dash
STAMINA_MAXIMA = 100
STAMINA_POR_SEGUNDO = 30
STAMINA_PAUSA = 0.5  # segundos sin gastar antes de empezar a recuperarse
COSTO_GOLPE = 12
COSTO_DASH = 25

# Mana: lo gasta la magia
MANA_MAXIMO = 100
MANA_POR_SEGUNDO = 8
COSTO_ENERGIA = 30

# Dash (durante el dash no recibes daño)
DASH_VELOCIDAD = 1200
DASH_DURACION = 0.15
DOBLE_TOQUE = 0.25  # segundos máximos entre los dos toques
DASH_ESPERA = 0.45  # tiempo entre el final de un dash y el siguiente

# Golpe cuerpo a cuerpo
GOLPE_ALCANCE = 85  # desde el centro del cubo
GOLPE_ANGULO = 70  # grados hacia cada lado de donde miras
GOLPE_DURACION = 0.12
GOLPE_ESPERA = 0.35
GOLPE_DANO = 1
GOLPE_EMPUJE = 520

# Magia de energía
PROBABILIDAD_MAGIA = 0.15  # de nacer con ella despierta: 0.15 = 15 %
PROBABILIDAD_MANA_DORMIDO = 0.50  # de nacer con mana sin despertar; el resto nace sin mana
PROBABILIDAD_DESPERTAR = 0.25  # con mana dormido, cada vez que quedas con 1 de vida
PRECIO_DESPERTAR = 150  # lo que cobra la vidente
ENERGIA_VELOCIDAD = 260
ENERGIA_RADIO = 14
ENERGIA_DANO = 3
ENERGIA_ESPERA = 1.5

# Enemigos y oleadas
TAMANO_ENEMIGO = 32
ENEMIGO_VIDA = 2  # suma 1 cada 4 oleadas
ENEMIGO_VELOCIDAD = 120
ENEMIGO_VELOCIDAD_POR_OLEADA = 6
ENEMIGO_VELOCIDAD_MAXIMA = 220
ENEMIGOS_PRIMERA_OLEADA = 4
ENEMIGOS_POR_OLEADA = 2  # cuántos más aparecen en cada oleada
TIEMPO_ENTRE_ENEMIGOS = 0.5
DESCANSO_ENTRE_OLEADAS = 2.0
OLEADAS_POR_DESCANSO = 5  # en la 0, 5, 10... se abre la puerta a la aldea
OLEADA_INICIAL = 0  # pon 9 para ir directo al jefe (se aplica al morir o en partida nueva)

# Jefe
OLEADAS_POR_JEFE = 10
TAMANO_JEFE = 90
JEFE_VIDA = 80
JEFE_VELOCIDAD = 130
JEFE_DISTANCIA_ATAQUE = 125  # a esta distancia empieza el aviso
JEFE_AVISO = 0.7  # tiempo para escapar del círculo
JEFE_RADIO_GOLPE = 150
JEFE_DESCANSO = 1.1

# Dinero
MONEDAS_INICIALES = 0  # solo en partida nueva
PRECIO_CASA = 300

# Lugares de "???" (posición en la pantalla)
LUGAR_RADIO = 38
PORTAL_MUNDO = (780, 270)
ALTAR_MAGIA = (180, 270)  # solo para desarrollo

# Aldea
TAMANO_NPC = 34
DISTANCIA_HABLAR = 80
PUERTA_ARRIBA = 210  # la salida va entre estas dos alturas
PUERTA_ABAJO = 330

# Efectos
ESTELA_DURACION = 0.25
MENSAJE_DURACION = 3.0
AVISO_DURACION = 0.3  # barra roja cuando no alcanza la stamina o el mana

# Colores (rojo, verde, azul)
COLOR_FONDO = (22, 24, 34)
COLOR_GRILLA = (34, 37, 51)
COLOR_VACIO = (8, 8, 12)
COLOR_CUBO = (90, 200, 250)
COLOR_DASH = (255, 255, 255)
COLOR_ESPERA = (60, 120, 155)
COLOR_ENEMIGO = (235, 90, 90)
COLOR_JEFE = (120, 40, 70)
COLOR_MONEDA = (250, 205, 90)
COLOR_MADERA = (122, 88, 58)
COLOR_ENERGIA = (190, 130, 255)
COLOR_PASTO = (38, 62, 48)
COLOR_CAMINO = (104, 88, 66)
COLOR_CERCA = (72, 50, 36)
COLOR_CASA = (176, 146, 108)
COLOR_TECHO = (140, 66, 58)
COLOR_STAMINA = (120, 215, 120)
COLOR_MANA = (90, 140, 255)
COLOR_TEXTO = (235, 238, 245)
COLOR_TEXTO_SUAVE = (140, 146, 165)
