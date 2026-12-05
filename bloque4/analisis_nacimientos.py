"""
Bloque 4 - Distribucion de la fecha de nacimiento de los jugadores del Mundial
Adquisicion y Visualizacion de Datos - IMAT
Grupo: Daniel Rueda Dujovne y Yago Rodríguez Goday

Ejecutar desde la raiz del repositorio: python bloque4/analisis_nacimientos.py
"""

import pandas as pd
import plotly.express as px

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]

jugadores = pd.read_csv("bloque4/jugadores_mundial_api.csv")

jugadores["fecha_nacimiento"] = pd.to_datetime(jugadores["fecha_nacimiento"])
jugadores["mes_nacimiento"] = jugadores["fecha_nacimiento"].dt.month

conteo = jugadores["mes_nacimiento"].value_counts().sort_index()
trimestres = jugadores["fecha_nacimiento"].dt.quarter.value_counts().sort_index()

print("Jugadores con fecha de nacimiento:", jugadores["fecha_nacimiento"].notna().sum())
print(conteo)
print(trimestres)

fig = px.bar(x=[MESES[int(mes) - 1] for mes in conteo.index],
    y=conteo.values,
    labels={"x": "Mes de nacimiento", "y": "Numero de jugadores"},
    title="Jugadores del Mundial 2026 por mes de nacimiento")
fig.show()