"""
Pruebas unitarias de la API (pytest).

Usan un conjunto de datos propio (fixture) para no depender del archivo real.
Ejecutar:  pytest -v
"""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.worldbank import parsear_respuesta  # noqa: E402

DATOS_PRUEBA = {
    "meta": {
        "pais": "Panamá", "indicador": "SH.IMM.MEAS", "descripcion": "Prueba",
        "unidad": "%", "fuente": "Prueba",
    },
    "registros": [
        {"anio": 2001, "valor": 95},
        {"anio": 2002, "valor": 90},
        {"anio": 2003, "valor": 85},
    ],
}


@pytest.fixture()
def client(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text(json.dumps(DATOS_PRUEBA), encoding="utf-8")
    return create_app(str(ruta)).test_client()


# ---- GET /vacunas ---------------------------------------------------------
def test_listar_todos(client):
    r = client.get("/vacunas")
    assert r.status_code == 200
    cuerpo = r.get_json()
    assert cuerpo["total"] == 3
    assert [d["anio"] for d in cuerpo["datos"]] == [2001, 2002, 2003]
    assert cuerpo["indicador"] == "SH.IMM.MEAS"


def test_listar_con_rango(client):
    cuerpo = client.get("/vacunas?desde=2002&hasta=2003").get_json()
    assert [d["anio"] for d in cuerpo["datos"]] == [2002, 2003]


def test_rango_invalido(client):
    assert client.get("/vacunas?desde=abc").status_code == 400
    assert client.get("/vacunas?desde=2005&hasta=2001").status_code == 400


# ---- GET /vacunas/<año> ---------------------------------------------------
def test_por_anio(client):
    r = client.get("/vacunas/2001")
    assert r.status_code == 200
    assert r.get_json()["datos"] == {"anio": 2001, "valor": 95}


def test_anio_inexistente(client):
    r = client.get("/vacunas/1900")
    assert r.status_code == 404
    assert "error" in r.get_json()


def test_anio_invalido(client):
    assert client.get("/vacunas/dos-mil").status_code == 400


# ---- Solo lectura ---------------------------------------------------------
@pytest.mark.parametrize("metodo", ["post", "put", "patch", "delete"])
@pytest.mark.parametrize("ruta", ["/vacunas", "/vacunas/2001", "/vacunas/provincia/Colon"])
def test_metodos_de_escritura_rechazados(client, metodo, ruta):
    r = getattr(client, metodo)(ruta)
    assert r.status_code == 405
    assert "solo lectura" in r.get_json()["error"]


# ---- GET /vacunas/provincia/<nombre> --------------------------------------
def test_provincia_ignora_acentos_y_mayusculas(client):
    a = client.get("/vacunas/provincia/Chiriquí").get_json()
    b = client.get("/vacunas/provincia/chiriqui").get_json()
    assert a == b
    assert a["provincia"] == "Chiriquí"
    assert a["simulado"] is True


def test_provincia_comarca_con_guion(client):
    r = client.get("/vacunas/provincia/ngabe-bugle")
    assert r.status_code == 200
    assert r.get_json()["provincia"] == "Ngäbe-Buglé"


def test_provincia_es_determinista_y_acotada(client):
    a = client.get("/vacunas/provincia/Darien").get_json()
    b = client.get("/vacunas/provincia/Darien").get_json()
    assert a == b
    assert all(0 <= d["valor_simulado"] <= 100 for d in a["datos"])


def test_provincia_filtra_por_anio(client):
    cuerpo = client.get("/vacunas/provincia/Colon?anio=2002").get_json()
    assert cuerpo["total"] == 1 and cuerpo["datos"][0]["valor_nacional"] == 90


def test_provincia_desconocida(client):
    assert client.get("/vacunas/provincia/Narnia").status_code == 404


# ---- Parser del Banco Mundial --------------------------------------------
def test_parsear_respuesta_descarta_nulos_y_ordena():
    payload = [{"page": 1}, [
        {"date": "2002", "value": 95.4},
        {"date": "2001", "value": None},
        {"date": "2000", "value": 97.0},
    ]]
    assert parsear_respuesta(payload) == [
        {"anio": 2000, "valor": 97.0}, {"anio": 2002, "valor": 95.4}]


def test_parsear_respuesta_invalida():
    with pytest.raises(ValueError):
        parsear_respuesta([{"message": [{"id": "120"}]}])
