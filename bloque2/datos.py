"""
Bloque 2 - Carga de los datasets generados en el Bloque 1.
Adquisicion y Visualizacion de Datos - IMAT, Comillas ICAI

Los tres Excel se leen una sola vez gracias a @st.cache_data: Streamlit
reejecuta el script completo cada vez que se toca un widget, y sin cache
releeria los ficheros en cada interaccion.
"""

import pandas as pd
import streamlit as st

def cargar():
    partidos = pd.read_excel("bloque1/partidosWC26.xlsx", index_col=0)
    eventos = pd.read_excel("bloque1/eventosWC26.xlsx", index_col=0)
    jugadores = pd.read_excel("bloque1/jugadoresWC2026.xlsx", index_col=0)
    return partidos, eventos, jugadores