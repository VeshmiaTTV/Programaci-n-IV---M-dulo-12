"""
Descarga la serie oficial SH.IMM.MEAS de Panamá desde la API del Banco Mundial y
reescribe data/panama_measles.json.

Uso:
    python scripts/actualizar_datos.py                    # 1983-2018 (rango del enlace del enunciado)
    python scripts/actualizar_datos.py --desde 1980 --hasta 2024
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.worldbank import parsear_respuesta  # noqa: E402

URL = ("https://api.worldbank.org/v2/country/PA/indicator/SH.IMM.MEAS"
       "?format=json&per_page=200&date={desde}:{hasta}")
DESTINO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "data", "panama_measles.json")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--desde", type=int, default=1983)
    ap.add_argument("--hasta", type=int, default=2018)
    args = ap.parse_args()

    url = URL.format(desde=args.desde, hasta=args.hasta)
    print(f"Descargando {url}")
    with urllib.request.urlopen(url, timeout=30) as resp:
        payload = json.load(resp)

    registros = parsear_respuesta(payload)
    if not registros:
        sys.exit("La API no devolvió datos para ese rango.")

    with open(DESTINO, "r", encoding="utf-8") as f:
        contenido = json.load(f)
    contenido["registros"] = registros
    with open(DESTINO, "w", encoding="utf-8") as f:
        json.dump(contenido, f, ensure_ascii=False, indent=2)
    print(f"OK: {len(registros)} registros guardados en {DESTINO}")


if __name__ == "__main__":
    main()
