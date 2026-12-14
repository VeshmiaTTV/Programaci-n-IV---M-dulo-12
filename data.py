"""
Capa de datos (solo lectura).

Carga el archivo JSON una sola vez al iniciar y ofrece consultas en memoria.
No existe ningún método que modifique los datos.
"""
import json


class RepositorioVacunas:
    """Acceso de solo lectura a la serie histórica de vacunación."""

    def __init__(self, ruta_archivo):
        with open(ruta_archivo, "r", encoding="utf-8") as f:
            contenido = json.load(f)
        self.meta = contenido["meta"]
        # Índice por año para búsquedas O(1)
        self._por_anio = {r["anio"]: r for r in contenido["registros"]}

    def todos(self, desde=None, hasta=None):
        """Devuelve los registros ordenados por año, opcionalmente filtrados por rango."""
        registros = [self._por_anio[a] for a in sorted(self._por_anio)]
        if desde is not None:
            registros = [r for r in registros if r["anio"] >= desde]
        if hasta is not None:
            registros = [r for r in registros if r["anio"] <= hasta]
        return registros

    def por_anio(self, anio):
        """Devuelve el registro de un año, o None si no existe."""
        return self._por_anio.get(anio)
