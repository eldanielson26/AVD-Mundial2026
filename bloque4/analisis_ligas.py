"""
Bloque 4 - Reparto de los jugadores del Mundial entre las cinco Grandes Ligas
Adquisicion y Visualizacion de Datos - IMAT
Grupo: Daniel Rueda Dujovne y Yago Rodríguez Goday

Ejecutar desde la raiz del repositorio: python bloque4/analisis_ligas.py
"""

import pandas as pd
import plotly.express as px

jugadores = pd.read_csv("bloque4/jugadores_mundial_api.csv")

# Marca si el jugador esta en alguna de las cinco Grandes Ligas
jugadores["en_grandes"] = jugadores["liga"] != "Otra liga"

#========================  LIGAS MAS REPRESENTADAS  ========================
conteo_ligas = jugadores[jugadores["en_grandes"]]["liga"].value_counts()
print(conteo_ligas)

fig1 = px.bar(x=conteo_ligas.index,
    y=conteo_ligas.values,
    labels={"x": "Liga", "y": "Jugadores del Mundial"},
    title="Jugadores del Mundial 2026 en cada una de las cinco Grandes Ligas")
fig1.show()

#========================  REPARTO POR SELECCION  ========================
tabla = jugadores.groupby(["seleccion_nacional", "liga"]).size()
tabla = tabla.reset_index(name="jugadores")

# Ordenamos las selecciones por cuantos jugadores tienen en las Grandes Ligas
orden = jugadores.groupby("seleccion_nacional")["en_grandes"].sum().sort_values()

fig2 = px.bar(tabla,
    x="jugadores",
    y="seleccion_nacional",
    color="liga",
    orientation="h",
    labels={"jugadores": "Jugadores", "seleccion_nacional": "Seleccion", "liga": "Liga"},
    title="Reparto de los jugadores de cada seleccion por liga")
fig2.update_yaxes(categoryorder="array", categoryarray=orden.index.tolist())
fig2.update_layout(height=1000)
fig2.show()

#========================  COMPARACION CON MUNDIALES PREVIOS  ========================
evolucion = pd.DataFrame({"mundial": ["2018", "2022", "2026"],
    "total": [736, 831, len(jugadores)],
    "grandes_ligas": [385, 417, jugadores["en_grandes"].sum()]})

evolucion["porcentaje"] = 100 * evolucion["grandes_ligas"] / evolucion["total"]
evolucion["porcentaje"] = evolucion["porcentaje"].round(1)
print(evolucion)

fig3 = px.bar(evolucion,
    x="mundial",
    y="porcentaje",
    text="porcentaje",
    labels={"mundial": "Mundial", "porcentaje": "% de jugadores en las 5 Grandes Ligas"},
    title="Peso de las cinco Grandes Ligas en los ultimos tres Mundiales")
fig3.show()