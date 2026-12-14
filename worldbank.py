"""
Utilidades para interpretar la respuesta de la API del Banco Mundial.

Formato de la API v2 (format=json): una lista de dos elementos
    [ {metadatos de paginación}, [ {"date": "2001", "value": 95.0, ...}, ... ] ]
Los años sin dato vienen con "value": null y se descartan.
"""


def parsear_respuesta(payload):
    """Convierte la respuesta cruda de la API en una lista [{anio, valor}] ordenada por año.

    Lanza ValueError si el formato no es el esperado (por ejemplo, un mensaje de error).
    """
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise ValueError("Respuesta inesperada de la API del Banco Mundial.")

    registros = []
    for fila in payload[1]:
        if fila.get("value") is None:
            continue  # año sin dato
        registros.append({"anio": int(fila["date"]), "valor": round(float(fila["value"]), 2)})
    return sorted(registros, key=lambda r: r["anio"])
