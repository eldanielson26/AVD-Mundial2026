"""
Bloque 4 - Coordenadas de los estadios del Mundial 2026 via Nominatim (OpenStreetMap)
Adquisicion y Visualizacion de Datos - IMAT
Autores: Daniel Rueda Dujovne y Yago Rodríguez Goday

Ejecutar desde la raiz del repositorio: python bloque4/estadios.py
"""

import time
from datetime import datetime

import pandas as pd
import requests

URL_NOMINATIM = "https://nominatim.openstreetmap.org/search"

# Nominatim exige identificarse con un User-Agent propio
CABECERAS = {"User-Agent": "proyecto-avd-mundial2026/1.0 (trabajo AVD)"}

# Codigos de pais ISO para acotar la busqueda
PAISES = {"USA": "us", "MEX": "mx", "CAN": "ca"}

partidos = pd.read_excel("bloque1/partidosWC26.xlsx", index_col=0)

estadios = partidos[["estadio", "ciudad_partido", "pais_partido"]].drop_duplicates()
estadios = estadios.sort_values("estadio").reset_index(drop=True)

# El nombre real del estadio va entre parentesis y fuera esta el nombre FIFA
estadios["nombre_real"] = estadios["estadio"].str.extract(r"\((.+)\)")
estadios["nombre_real"] = estadios["nombre_real"].fillna(estadios["estadio"])

sesion = requests.Session()
sesion.headers.update(CABECERAS)

latitudes = []
longitudes = []

for fila in estadios.itertuples():
    consulta = f"{fila.nombre_real}, {fila.ciudad_partido}"
    parametros = {
        "q": consulta,
        "format": "json",
        "limit": 1,
        "countrycodes": PAISES[fila.pais_partido],
    }

    respuesta = sesion.get(URL_NOMINATIM, params=parametros, timeout=10)
    respuesta.raise_for_status()
    resultados = respuesta.json()

    if resultados:
        latitudes.append(float(resultados[0]["lat"]))
        longitudes.append(float(resultados[0]["lon"]))
        print(f"{fila.nombre_real}: {resultados[0]['lat']}, {resultados[0]['lon']}")
    else:
        latitudes.append(None)
        longitudes.append(None)
        print(f"{fila.nombre_real}: SIN RESULTADO")

    time.sleep(1)

estadios["latitud"] = latitudes
estadios["longitud"] = longitudes
estadios["extraido_en"] = datetime.now().isoformat(timespec="seconds")

estadios.to_csv("bloque4/estadios_coordenadas.csv", index=False)

print()
print("Estadios sin coordenadas:", estadios["latitud"].isna().sum())