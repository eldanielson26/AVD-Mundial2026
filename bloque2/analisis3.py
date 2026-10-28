import streamlit as st
import pandas as pd
import plotly.express as px

def mostrar(partidos:pd.DataFrame, eventos:pd.DataFrame, jugadores:pd.DataFrame):

    st.header("Análisis 3 - Impacto Arbitral")
    st.subheader("Distribución del número de tarjetas por partido según la ronda")
    TARJETAS = ['Yellow Card' , 'Red Card']
    tarjetas = eventos[eventos['tipo_evento'].isin]