"""
Datos regionales SIMULADOS.

El indicador SH.IMM.MEAS del Banco Mundial solo existe a nivel nacional. Para cumplir
el endpoint opcional /vacunas/provincia/<nombre>, se generan valores simulados a partir
del dato nacional del año:

    valor_simulado = valor_nacional + sesgo_de_la_provincia + ruido_determinista

* El sesgo es fijo por provincia (las comarcas indígenas y zonas de difícil acceso
  tienden a menor cobertura). Es una suposición ilustrativa, NO un dato real.
* El ruido es determinista (SHA-256 de "provincia:año"), así que la misma consulta
  siempre devuelve el mismo resultado (importante para pruebas y reproducibilidad).
"""
import hashlib
import re
import unicodedata

# nombre normalizado -> (nombre oficial, sesgo en puntos porcentuales)
PROVINCIAS = {
    "bocas del toro": ("Bocas del Toro", -5),
    "chiriqui": ("Chiriquí", 0),
    "cocle": ("Coclé", 1),
    "colon": ("Colón", -1),
    "darien": ("Darién", -6),
    "herrera": ("Herrera", 2),
    "los santos": ("Los Santos", 2),
    "panama": ("Panamá", 2),
    "panama oeste": ("Panamá Oeste", 1),
    "veraguas": ("Veraguas", -2),
    "guna yala": ("Guna Yala", -7),
    "embera wounaan": ("Emberá-Wounaan", -8),
    "ngabe bugle": ("Ngäbe-Buglé", -9),
}


def normalizar(texto):
    """Minúsculas, sin acentos, guiones/guiones bajos como espacios, espacios colapsados."""
    sin_acentos = unicodedata.normalize("NFKD", texto)
    sin_acentos = "".join(c for c in sin_acentos if not unicodedata.combining(c))
    sin_acentos = re.sub(r"[-_]+", " ", sin_acentos.lower())
    return re.sub(r"\s+", " ", sin_acentos).strip()


def buscar_provincia(nombre):
    """Devuelve el nombre oficial de la provincia/comarca o None si no existe."""
    entrada = PROVINCIAS.get(normalizar(nombre))
    return entrada[0] if entrada else None


def listar_provincias():
    """Nombres oficiales de todas las provincias y comarcas disponibles."""
    return [nombre for nombre, _ in PROVINCIAS.values()]


def simular_valor(provincia, anio, valor_nacional):
    """Calcula el valor simulado (0-100, un decimal) para una provincia y año."""
    _, sesgo = PROVINCIAS[normalizar(provincia)]
    digest = hashlib.sha256(f"{provincia}:{anio}".encode("utf-8")).digest()
    ruido = (digest[0] % 5) - 2  # entero en [-2, 2]
    return round(min(100.0, max(0.0, valor_nacional + sesgo + ruido)), 1)
