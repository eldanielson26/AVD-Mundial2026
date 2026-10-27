"""
Bloque 2 - Analisis 1: Ventanas de Partidos
Adquisicion y Visualizacion de Datos - IMAT, Comillas ICAI
"""

import streamlit as st
import plotly.express as px

def mostrar(partidos, eventos, jugadores):
    st.header("Análisis 1 - Ventanas de Partidos")

    st.subheader("Eventos de un partido")

    etiquetas = (partidos.index.astype(str) + " - "
                 + partidos["seleccion_local"] + " vs "
                 + partidos["seleccion_visitante"]
                 + " (" + partidos["ronda"] + ")")

    elegido = st.selectbox("Partido", etiquetas, key="a1_partido")
    id_partido = int(elegido.split(" - ")[0])

    eventos_partido = eventos[eventos["index_partido"] == id_partido]
    st.write(eventos_partido)