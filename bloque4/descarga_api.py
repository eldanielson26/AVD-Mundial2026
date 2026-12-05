"""
Bloque 4 - Descarga de datos de jugadores desde la API de football-data.org
Adquisicion y Visualizacion de Datos - IMAT
Grupo: Daniel Rueda Dujovne y Yago Rodríguez Goday

Ejecutar desde la raiz del repositorio: python bloque4/descarga_api.py
Requiere la variable de entorno FOOTBALL_DATA_TOKEN
"""

import os
import time
from datetime import datetime

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

TOKEN = os.environ.get("FOOTBALL_DATA_TOKEN")
if TOKEN is None:
    raise RuntimeError("Falta la variable de entorno FOOTBALL_DATA_TOKEN")

# Competiciones accesibles con el plan gratuito. Las cinco primeras son las
# cinco Grandes Ligas y las demas se usan unicamente para ampliar la
# cobertura de fechas de nacimiento.
COMPETICIONES = {
    "PD": "LaLiga",
    "PL": "Premier League",
    "BL1": "Bundesliga",
    "SA": "Serie A",
    "FL1": "Ligue 1",
    "DED": "Eredivisie",
    "PPL": "Primeira Liga",
    "ELC": "Championship",
    "BSA": "Brasileirao",
    "CLI": "Copa Libertadores",
    "CL": "Champions League",
    "EC": "Eurocopa",
    "WC": "Mundial",
}

# Una sesion reutiliza la conexion y envia siempre las mismas cabeceras
sesion = requests.Session()
sesion.headers.update({"X-Auth-Token": TOKEN})

# Reintentos automaticos ante errores temporales: 429 por exceder el limite
# de peticiones y 5xx del servidor, esperando cada vez mas
reintentos = Retry(total=3, backoff_factor=1,status_forcelist=[429, 500, 502, 503, 504])
sesion.mount("https://", HTTPAdapter(max_retries=reintentos))

filas = []

for codigo, nombre_competicion in COMPETICIONES.items():
    url = f"https://api.football-data.org/v4/competitions/{codigo}/teams"
    respuesta = sesion.get(url, timeout=10)
    respuesta.raise_for_status()
    print(f"{codigo} -> {respuesta.status_code}")

    equipos = respuesta.json()["teams"]

    for equipo in equipos:
        for jugador in equipo.get("squad", []):
            filas.append({
                "nombre_api": jugador["name"],
                "fecha_nacimiento": jugador.get("dateOfBirth"),
                "posicion_api": jugador.get("position"),
                "nacionalidad": jugador.get("nationality"),
                "club_api": equipo["name"],
                "competicion": nombre_competicion,
            })

    time.sleep(6)

jugadores_api = pd.DataFrame(filas)

# Los datos de la API cambian con cada mercado de fichajes: guardamos cuando se extrajeron
jugadores_api["extraido_en"] = datetime.now().isoformat(timespec="seconds")

jugadores_api.to_csv("bloque4/jugadores_api.csv", index=False)

print(f"Jugadores descargados: {len(jugadores_api)}")
print(jugadores_api.head())