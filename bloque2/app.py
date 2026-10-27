"""
Bloque 2 - Aplicacion principal de Streamlit.
Ejecutar desde la raiz del repositorio: streamlit run bloque2/app.py
"""

import streamlit as st
from datos import cargar
import analisis1, analisis2, analisis3

st.set_page_config(page_title="Mundial 2026", layout="wide")

partidos, eventos, jugadores = cargar()

st.title("Análisis del Mundial 2026")
st.caption("Adquisición y Visualización de Datos · IMAT · Daniel Rueda y Yago")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Partidos", len(partidos))
col2.metric("Selecciones", jugadores["seleccion_nacional"].nunique())
col3.metric("Goles", int((eventos["tipo_evento"] == "gol").sum()))
col4.metric("Tarjetas", int(eventos["tipo_evento"].isin(["tarjeta amarilla", "tarjeta roja"]).sum()))

st.divider()

tab1, tab2, tab3 = st.tabs(["Ventanas de Partidos","Rendimiento de Jugadores","Impacto Arbitral"])

with tab1:
    analisis1.mostrar(partidos, eventos, jugadores)
with tab2:
    analisis2.mostrar(partidos, eventos, jugadores)
with tab3:
    analisis3.mostrar(partidos, eventos, jugadores)