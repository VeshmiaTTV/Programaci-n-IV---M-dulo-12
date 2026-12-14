"""
Fábrica de la aplicación Flask.

Uso:  from app import create_app;  app = create_app()
"""
import os

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from .data import RepositorioVacunas
from .routes import bp

RUTA_DATOS_POR_DEFECTO = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "panama_measles.json"
)


def create_app(ruta_datos=None):
    """Crea y configura la app. 'ruta_datos' permite inyectar otro JSON (útil en pruebas)."""
    app = Flask(__name__)
    app.json.ensure_ascii = False  # tildes legibles en la respuesta
    app.json.sort_keys = False

    ruta = ruta_datos or os.environ.get("VACUNAS_DATA_FILE", RUTA_DATOS_POR_DEFECTO)
    app.config["REPOSITORIO"] = RepositorioVacunas(ruta)
    app.register_blueprint(bp)

    @app.errorhandler(HTTPException)
    def manejar_http(e):
        # 404 de ruta inexistente, 405 de método no permitido (POST/PUT/DELETE), etc.
        mensaje = e.description
        if e.code == 405:
            mensaje = "Método no permitido: esta API es de solo lectura (únicamente GET)."
        return jsonify({"error": mensaje, "codigo": e.code}), e.code

    @app.errorhandler(Exception)
    def manejar_inesperado(e):
        app.logger.exception("Error no controlado")
        return jsonify({"error": "Error interno del servidor.", "codigo": 500}), 500

    return app
