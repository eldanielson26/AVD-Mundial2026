"""
Bloque 2 - Analisis 1: Ventanas de Partidos
Adquisicion y Visualizacion de Datos - IMAT, Comillas ICAI
"""

import streamlit as st
import plotly.express as px

def mostrar(partidos, eventos, jugadores):
    st.header("Análisis 1 - Ventanas de Partidos")

    #Grafico 1 eventos de un partido
    st.subheader("Eventos de un partido")

    #Etiqueta: "12 - Mexico vs South Africa (grupos)"
    etiquetas = (partidos.index.astype(str) + " - "
                 + partidos["seleccion_local"] + " vs "
                 + partidos["seleccion_visitante"]
                 + " (" + partidos["ronda"] + ")")

    elegido = st.selectbox("Partido", etiquetas, key="a1_partido")
    id_partido = int(elegido.split(" - ")[0])

    eventos_partido = eventos[eventos["index_partido"] == id_partido]

    # Cada evento vale una unidad de altura
    datos_grafico = eventos_partido.assign(conteo=1)

    fig1 = px.bar(
        datos_grafico,
        x="minuto_evento",
        y="conteo",
        color="tipo_evento",
        hover_data=["nombre_jugador"],
        labels={"minuto_evento": "Minuto",
                "conteo": "Eventos",
                "tipo_evento": "Tipo de evento"},
        title=elegido,
    )
    st.plotly_chart(fig1, use_container_width=True)

    #Grafico 2 mapa de calor de densidad de eventos
    st.subheader("Densidad de eventos a lo largo del partido")

    #Como eventos no tiene la ronda, nos la traemos de partidos usando el index_partido
    eventos_ronda = eventos.assign(ronda=eventos["index_partido"].map(partidos["ronda"]))

    col1, col2 = st.columns(2)
    tipos = col1.multiselect("Tipo de evento",
                             sorted(eventos["tipo_evento"].unique()),
                             default=sorted(eventos["tipo_evento"].unique()),
                             key="a1_tipos")
    rondas = col2.multiselect("Ronda",
                              list(partidos["ronda"].unique()),
                              default=list(partidos["ronda"].unique()),
                              key="a1_rondas")

    filtrados = eventos_ronda[(eventos_ronda["tipo_evento"].isin(tipos)) & (eventos_ronda["ronda"].isin(rondas))]

    if filtrados.empty:
        st.warning("Selecciona al menos un tipo de evento y una ronda.")
    else:
        fig2 = px.density_heatmap(
            filtrados,
            x="minuto_evento",
            y="tipo_evento",
            nbinsx=12,
            color_continuous_scale="Oranges",
            labels={"minuto_evento": "Minuto",
                    "tipo_evento": "Tipo de evento"},
        )
        st.plotly_chart(fig2, use_container_width=True)

    #Grafico 3 eventos a favor y en contra de una seleccion
    st.subheader("Eventos a favor y en contra de una selección")

    selecciones = sorted(jugadores["seleccion_nacional"].unique())
    sel = st.selectbox("Selección", selecciones, key="a1_seleccion")

    # Partidos que ha disputado esa seleccion, como local o como visitante
    jugados = partidos[(partidos["seleccion_local"] == sel)| (partidos["seleccion_visitante"] == sel)].index

    # Todos los eventos de esos partidos, es decir, los suyos y los del rival
    eventos_sel = eventos[eventos["index_partido"].isin(jugados)].copy()

    positivos = ["gol", "asistencia", "penalty marcado"]
    es_propio = eventos_sel["seleccion_evento"] == sel
    es_positivo = eventos_sel["tipo_evento"].isin(positivos)

    # Por defecto en contra, y marcamos a favor los dos casos que lo son
    eventos_sel["signo"] = "En contra"
    eventos_sel.loc[es_propio & es_positivo, "signo"] = "A favor"
    eventos_sel.loc[~es_propio & ~es_positivo, "signo"] = "A favor"

    eventos_sel["etiqueta"] = (eventos_sel["tipo_evento"]
                               + " - " + eventos_sel["signo"])

    fig3 = px.pie(eventos_sel, names="etiqueta", title=sel)

    st.plotly_chart(fig3, use_container_width=True)