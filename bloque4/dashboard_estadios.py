"""
Bloque 4 - Dashboard de estadios del Mundial 2026 con Streamlit y Plotly
Adquisicion y Visualizacion de Datos - IMAT
Autores: Daniel Rueda Dujovne y Yago Rodríguez Goday

Ejecutar desde la raiz del repositorio: streamlit run bloque4/dashboard_estadios.py
"""

import pandas as pd
import plotly.express as px
import streamlit as st


@st.cache_data
def cargar():
    partidos = pd.read_excel("bloque1/partidosWC26.xlsx", index_col=0)
    partidos["goles"] = partidos["marcador_local"] + partidos["marcador_visitante"]
    estadios = pd.read_csv("bloque4/estadios_coordenadas.csv")
    return partidos, estadios


st.set_page_config(page_title="Estadios del Mundial 2026", layout="wide")

partidos, estadios = cargar()

st.title("Estadios del Mundial 2026")

rondas = ["Todas"] + sorted(partidos["ronda"].unique())
ronda = st.selectbox("Ronda", rondas)

if ronda != "Todas":
    partidos = partidos[partidos["ronda"] == ronda]

resumen = partidos.groupby("estadio").agg(
    partidos_jugados=("goles", "size"),
    goles=("goles", "sum"),
).reset_index()

resumen = resumen.merge(estadios, on="estadio", how="left")

fig = px.scatter_geo(
    resumen,
    lat="latitud",
    lon="longitud",
    size="partidos_jugados",
    color="goles",
    color_continuous_scale="Reds",
    scope="north america",
    hover_name="estadio",
    hover_data=["ciudad_partido", "partidos_jugados", "goles"],
    labels={"partidos_jugados": "Partidos", "goles": "Goles"},
)

st.plotly_chart(fig, use_container_width=True)
st.dataframe(resumen[["estadio", "ciudad_partido", "partidos_jugados", "goles"]])