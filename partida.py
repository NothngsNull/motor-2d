"""El progreso del jugador y su guardado en guardado.json."""

import json
import random
from pathlib import Path

import ajustes
from misiones import crear_misiones

ARCHIVO = Path(__file__).with_name("guardado.json")


class Partida:
    def __init__(self, archivo=None):
        self.archivo = archivo  # None = no se guarda
        self.nueva = True  # False si se cargó de un archivo
        self.muertes = 0
        self.generacion = 1  # siempre 1 mientras no se pueda tener más personajes
        # Esto se conserva al morir.
        self.monedas = ajustes.MONEDAS_INICIALES
        self.casa = False
        self.misiones = crear_misiones()
        self.nacer()

    def nacer(self):
        """Al empezar y después de cada muerte se sortea el mana."""
        sorteo = random.random()
        self.magia = sorteo < ajustes.PROBABILIDAD_MAGIA
        # Dormido: lo tiene, pero hay que despertarlo para usarlo.
        limite = ajustes.PROBABILIDAD_MAGIA + ajustes.PROBABILIDAD_MANA_DORMIDO
        self.mana_dormido = not self.magia and sorteo < limite
        self.oleada = ajustes.OLEADA_INICIAL  # último descanso alcanzado

    def despertar_magia(self):
        self.magia = True
        self.mana_dormido = False

    def registrar_derrota(self, tipo):
        """Avanza las misiones y devuelve las monedas ganadas."""
        ganadas = 0
        for mision in self.misiones:
            if mision.objetivo != tipo:
                continue
            mision.progreso += 1
            if mision.progreso >= mision.meta:
                mision.progreso = 0
                mision.veces += 1
                ganadas += mision.premio
        self.monedas += ganadas
        return ganadas

    # --- Guardado ---

    def guardar(self):
        if self.archivo is None:
            return
        datos = {
            "muertes": self.muertes,
            "generacion": self.generacion,
            "monedas": self.monedas,
            "casa": self.casa,
            "magia": self.magia,
            "mana_dormido": self.mana_dormido,
            "oleada": self.oleada,
            "misiones": {m.clave: {"progreso": m.progreso, "veces": m.veces} for m in self.misiones},
        }
        # Se escribe aparte y se reemplaza al final: si algo falla a la mitad,
        # el guardado anterior queda intacto.
        temporal = self.archivo.with_suffix(".tmp")
        try:
            temporal.write_text(json.dumps(datos, indent=2), encoding="utf-8")
            temporal.replace(self.archivo)
        except OSError as error:
            print(f"No se pudo guardar la partida: {error}")

    @classmethod
    def cargar(cls, archivo=ARCHIVO):
        """Carga la partida guardada, o empieza una nueva si no hay."""
        partida = cls(archivo)
        if not archivo.exists():
            return partida
        try:
            partida._aplicar(json.loads(archivo.read_text(encoding="utf-8")))
        except (OSError, ValueError, TypeError, AttributeError) as error:
            # No se borra: queda apartado por si se puede rescatar.
            danado = archivo.with_suffix(".danado.json")
            print(f"El guardado no se pudo leer ({error}). Quedó en {danado.name}")
            try:
                archivo.replace(danado)
            except OSError:
                pass
            return cls(archivo)
        partida.nueva = False
        return partida

    def _aplicar(self, datos):
        # Lo que falte (por ejemplo, de una versión anterior) queda con su valor inicial.
        for nombre in ("muertes", "generacion", "monedas", "oleada"):
            setattr(self, nombre, int(datos.get(nombre, getattr(self, nombre))))
        for nombre in ("casa", "magia", "mana_dormido"):
            setattr(self, nombre, bool(datos.get(nombre, getattr(self, nombre))))
        guardadas = datos.get("misiones", {})
        for mision in self.misiones:
            avance = guardadas.get(mision.clave, {})
            mision.progreso = int(avance.get("progreso", 0))
            mision.veces = int(avance.get("veces", 0))
