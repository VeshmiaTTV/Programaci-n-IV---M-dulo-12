# API de vacunación contra el sarampión en Panamá (SH.IMM.MEAS)

API REST **de solo lectura (GET)** hecha con Flask. Expone el indicador del Banco Mundial
*Immunization, measles (% of children ages 12-23 months)* para Panamá.

## ⚠️ Estado de los datos (leer primero)

El archivo `data/panama_measles.json` que se incluye es **parcial**: solo contiene los años que pude
verificar al construir el proyecto (2000–2006, 2020, 2023, 2024; valores redondeados). La serie completa
(1983–2018, el rango del enlace del enunciado) no estaba accesible desde mi entorno.

Para cargar la serie oficial completa (necesita internet):

```bash
python scripts/actualizar_datos.py                      # 1983-2018
python scripts/actualizar_datos.py --desde 1980 --hasta 2024
```

El script descarga de `api.worldbank.org`, descarta años sin dato y reescribe el JSON.

## Instalación y ejecución

```bash
pip install -r requirements.txt
python run.py            # http://127.0.0.1:5000
pytest -v                # pruebas
```

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Lista de endpoints y estado de los datos |
| GET | `/vacunas` | Todos los registros. Filtros: `?desde=AAAA&hasta=AAAA` |
| GET | `/vacunas/<año>` | Registro de un año (ej. `/vacunas/2001`) |
| GET | `/vacunas/provincias` | Provincias/comarcas disponibles |
| GET | `/vacunas/provincia/<nombre>` | Serie **simulada** por provincia. Filtro: `?anio=AAAA` |

Cualquier `POST`, `PUT`, `PATCH` o `DELETE` devuelve `405`.

### Ejemplo

```
GET /vacunas/2001
{
  "pais": "Panamá",
  "indicador": "SH.IMM.MEAS",
  "unidad": "% de niños de 12 a 23 meses",
  "fuente": "Banco Mundial, ...",
  "datos": { "anio": 2001, "valor": 95 }
}
```

Errores (siempre JSON): `400` parámetro inválido, `404` año/provincia inexistente, `405` método no permitido.

## Datos regionales simulados

El Banco Mundial **no publica este indicador por provincia**. El endpoint regional calcula
`valor_nacional + sesgo_por_provincia + ruido_determinista` (ver `app/regional.py`). Es una ilustración,
**no un dato real**; las respuestas incluyen `"simulado": true` y un aviso. Es determinista: la misma
consulta siempre devuelve lo mismo. El nombre admite mayúsculas, tildes y guiones indistintamente
(`Chiriquí`, `chiriqui`, `ngabe-bugle`).

## Estructura

```
app/__init__.py     Fábrica de la app y manejo de errores
app/routes.py       Endpoints (solo GET)
app/data.py         Repositorio de solo lectura sobre el JSON
app/regional.py     Simulación regional determinista
app/worldbank.py    Parser de la respuesta de la API del Banco Mundial
data/               panama_measles.json
scripts/            actualizar_datos.py
tests/test_api.py   25 pruebas (pytest)
run.py              Punto de entrada
```

Fuente: Banco Mundial (WDI) con datos de OMS/UNICEF, licencia CC BY-4.0.
