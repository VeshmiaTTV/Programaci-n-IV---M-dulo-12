"""
Endpoints de la API. Todos son GET (solo lectura).
"""
from flask import Blueprint, current_app, jsonify, request

from . import regional

bp = Blueprint("vacunas", __name__)


def _repo():
    return current_app.config["REPOSITORIO"]


def _error(status, mensaje):
    """Respuesta de error uniforme en JSON."""
    return jsonify({"error": mensaje, "codigo": status}), status


def _envoltorio(**extra):
    """Metadatos comunes a todas las respuestas de datos."""
    meta = _repo().meta
    base = {
        "pais": meta["pais"],
        "indicador": meta["indicador"],
        "descripcion": meta["descripcion"],
        "unidad": meta["unidad"],
        "fuente": meta["fuente"],
    }
    base.update(extra)
    return base


def _entero_opcional(nombre):
    """Lee un parámetro de query entero. Devuelve (valor, error_msg)."""
    crudo = request.args.get(nombre)
    if crudo is None:
        return None, None
    try:
        return int(crudo), None
    except ValueError:
        return None, f"El parámetro '{nombre}' debe ser un año entero (ej. 2001)."


@bp.get("/")
def raiz():
    """Descubrimiento: lista los endpoints disponibles."""
    return jsonify({
        "nombre": "API de vacunación contra el sarampión en Panamá (SH.IMM.MEAS)",
        "solo_lectura": True,
        "endpoints": {
            "GET /vacunas": "Todos los registros (filtros opcionales ?desde=AAAA&hasta=AAAA)",
            "GET /vacunas/<año>": "Registro de un año",
            "GET /vacunas/provincias": "Provincias y comarcas disponibles (datos simulados)",
            "GET /vacunas/provincia/<nombre>": "Serie simulada por provincia (opcional ?anio=AAAA)",
        },
    })


@bp.get("/vacunas")
def listar():
    """Devuelve todos los registros, con filtro opcional por rango de años."""
    desde, err = _entero_opcional("desde")
    if err:
        return _error(400, err)
    hasta, err = _entero_opcional("hasta")
    if err:
        return _error(400, err)
    if desde is not None and hasta is not None and desde > hasta:
        return _error(400, "'desde' no puede ser mayor que 'hasta'.")

    datos = _repo().todos(desde, hasta)
    return jsonify(_envoltorio(total=len(datos), datos=datos))


@bp.get("/vacunas/provincias")
def provincias():
    """Lista de provincias/comarcas válidas para el endpoint regional."""
    return jsonify({"simulado": True, "provincias": regional.listar_provincias()})


@bp.get("/vacunas/provincia/<nombre>")
def por_provincia(nombre):
    """Serie SIMULADA para una provincia (el Banco Mundial no publica datos regionales)."""
    provincia = regional.buscar_provincia(nombre)
    if provincia is None:
        return _error(404, f"Provincia o comarca '{nombre}' no encontrada. "
                           "Consulte GET /vacunas/provincias.")

    anio_filtro, err = _entero_opcional("anio")
    if err:
        return _error(400, err)

    registros = _repo().todos()
    if anio_filtro is not None:
        registros = [r for r in registros if r["anio"] == anio_filtro]
        if not registros:
            return _error(404, f"No hay datos para el año {anio_filtro}.")

    datos = [
        {
            "anio": r["anio"],
            "valor_nacional": r["valor"],
            "valor_simulado": regional.simular_valor(provincia, r["anio"], r["valor"]),
        }
        for r in registros
    ]
    return jsonify(_envoltorio(
        provincia=provincia,
        simulado=True,
        aviso=("Datos regionales SIMULADOS a partir del dato nacional. "
               "El Banco Mundial no publica este indicador por provincia."),
        total=len(datos),
        datos=datos,
    ))


@bp.get("/vacunas/<anio>")
def por_anio(anio):
    """Devuelve el registro de un año concreto."""
    try:
        anio_int = int(anio)
    except ValueError:
        return _error(400, f"'{anio}' no es un año válido. Use un entero, p. ej. 2001.")

    registro = _repo().por_anio(anio_int)
    if registro is None:
        return _error(404, f"No hay datos para el año {anio_int}.")
    return jsonify(_envoltorio(datos=registro))
