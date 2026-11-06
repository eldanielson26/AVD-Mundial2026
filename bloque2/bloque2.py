"""
Bloque 2 - Analisis y visualizacion del Mundial 2026 con Plotly y Streamlit
Adquisicion y Visualizacion de Datos - IMAT
Autores: Daniel Rueda Dujovne y Yago Rodríguez Goday

Ejecutar desde la raiz del repositorio: streamlit run bloque2/bloque2.py
Requiere: pandas, plotly, streamlit y openpyxl
"""

import pandas as pd
import streamlit as st
import plotly.express as px


#========================  CARGA DE DATOS  ========================

def cargar():
    partidos = pd.read_excel("bloque1/partidosWC26.xlsx", index_col=0)
    eventos = pd.read_excel("bloque1/eventosWC26.xlsx", index_col=0)
    jugadores = pd.read_excel("bloque1/jugadoresWC2026.xlsx", index_col=0)
    return partidos, eventos, jugadores


#========================  ANALISIS 1 - VENTANAS DE PARTIDOS  ========================

def analisis_1(partidos, eventos, jugadores):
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


#========================  ANALISIS 2 - RENDIMIENTO DE JUGADORES CLAVE  ========================

def analisis_2(partidos:pd.DataFrame, eventos:pd.DataFrame, jugadores:pd.DataFrame):
    st.header("Análisis 2 - Rendimiento de Jugadores Clave")                      # PASO 1: Título

    st.subheader("Valor de mercado vs calificación media")
    df4 = jugadores.reset_index()                                               # PASO 2: Preparación de datos
    mascara = (df4["minutos_jugados"] >= 180) & (df4["valor_mercado"] > 0)
    df4 = df4[mascara]

    c1, c2, c3 = st.columns(3)                                                  # PASO 3: Selectores
    sel = c1.multiselect("Selección", sorted(df4["seleccion_nacional"].unique()), key="a2_g4_sel")
    pos = c2.multiselect("Posición", sorted(df4["posicion"].unique()), key="a2_g4_pos")
    pj_min, pj_max = int(df4["partidos_jugados"].min()), int(df4["partidos_jugados"].max())
    pj = c3.slider("Partidos jugados", pj_min, pj_max, (pj_min, pj_max), key="a2_g4_pj")

    mascara = df4["partidos_jugados"].between(*pj)                              # PASO 4: Aplicación de filtros
    if sel:
        mascara = mascara & df4["seleccion_nacional"].isin(sel)
    if pos:
        mascara = mascara & df4["posicion"].isin(pos)
    df4 = df4[mascara]

    fig4 = px.scatter(df4, x="valor_mercado", y="calificacion_media", color="posicion",   # PASO 5: Dibujar
                      hover_name="nombre_jugador", hover_data=["seleccion_nacional", "partidos_jugados"],
                      log_x=True, opacity=0.6,
                      labels={"valor_mercado": "Valor de mercado (M€, escala log)",
                              "calificacion_media": "Calificación media"})
    st.plotly_chart(fig4, use_container_width=True)

    p = df4["valor_mercado"].corr(df4["calificacion_media"])                    # PASO 6: Correlación
    s = df4["valor_mercado"].corr(df4["calificacion_media"], method="spearman")
    st.write(f"{len(df4)} jugadores · Pearson: {p:.2f} · Spearman: {s:.2f}")

    # gráfico 5

    st.subheader('Top 15 por métrica de rendimiento')

    df5 = jugadores.reset_index()
    orden = df5.dropna(subset=['valor_mercado']).sort_values('valor_mercado', ascending=False)
    orden['pos'] = range(1 , len(orden) + 1)
    orden['rank_valor'] = orden.groupby('valor_mercado')['pos'].transform('min')

    df5['rank_valor'] = orden['rank_valor']
    # filtro minutos
    df5 = df5[df5['minutos_jugados'] >= 180].copy()
    # métricas por minuto

    m = df5['minutos_jugados']
    df5['goles/min'] = df5['goles'] / m
    df5['goles+asist/min'] = (df5['goles'] + df5['asistencias']) / m
    df5['amarillas/min'] = df5['tarjetas_amarillas'] / m
    df5['rojas/min'] = df5['tarjetas_rojas'] / m
    df5['concedidos/min'] = df5['goles_concedidos'] / m
    df5['asist/min'] = df5['asistencias'] / m


    es_portero = df5['posicion'] == 'GK'
    df5.loc[~es_portero,'concedidos/min'] = None
    metricas = ["goles/min", "asist/min", "goles+asist/min",
                "amarillas/min", "rojas/min", "concedidos/min"]
    menos_es_mejor = ["amarillas/min", "rojas/min", "concedidos/min"]

    pct = pd.DataFrame(index=df5.index)
    for col in metricas:
        pct[col] = df5.groupby("posicion")[col].rank(
            pct=True, ascending=col not in menos_es_mejor)

    df5['indice_rendimiento'] = 100 * pct.mean(axis=1)
    #grafico 5
    metrica = st.selectbox("Métrica", metricas + ["indice_rendimiento"],
                           key="a2_g5_metrica")

    top15 = df5.dropna(subset=[metrica]).nlargest(15, metrica).copy()
    top15["etiqueta"] = (top15["nombre_jugador"] + " · "
                         + top15["rank_valor"].astype(int).astype(str) + "º en valor")

    fig5 = px.bar(top15, x=metrica, y="etiqueta", orientation="h",
                  hover_data=["seleccion_nacional", "posicion", "valor_mercado"],
                  labels={"etiqueta": ""})
    fig5.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(fig5, use_container_width=True)

    # gráfico 6
    st.subheader('Minutos, calificación y valor de mercado')

    df6 = jugadores.reset_index()
    df6 = df6[(df6['calificacion_media'] > 0) & (df6['valor_mercado'] > 0)].copy()
    c1, c2 = st.columns(2)

    sel = c1.multiselect('Selección', sorted(df6['seleccion_nacional'].unique()), key='a2_g6_sel')
    pos = c2.multiselect('Posición', sorted(df6['posicion'].unique()), key='a2_g6_pos')

    if sel:
        df6 = df6[df6['seleccion_nacional'].isin(sel)]
    if pos:
        df6 = df6[df6['posicion'].isin(pos)]


    df6['marco'] = (df6['goles'] > 0).map({True:'Ha marcado', False:'No ha marcado'})

    # Gráfico
    fig6 = px.scatter(df6, x='minutos_jugados', y='calificacion_media', size='valor_mercado',
                      color='marco', size_max=40, opacity=0.6,
                      color_discrete_map={'Ha marcado': 'red', 'No ha marcado': 'grey'},
                      hover_name='nombre_jugador', hover_data=['seleccion_nacional', 'posicion'])
    st.plotly_chart(fig6, use_container_width=True)


#========================  ANALISIS 3 - IMPACTO ARBITRAL  ========================

def analisis_3(partidos:pd.DataFrame, eventos:pd.DataFrame, jugadores:pd.DataFrame):
    st.header('Análisis 3 - Impacto Arbitral')

    # gráfico 7
    st.subheader('Tarjetas por partido según la ronda')

    # contar tarjetas por partido
    TARJETAS = ['tarjeta amarilla', 'tarjeta roja']          # cambiar si en el Excel están traducidas
    tarjetas = eventos[eventos['tipo_evento'].isin(TARJETAS)]
    conteo = tarjetas.groupby('index_partido').size()

    # unir con partidos (los que no tienen tarjetas -> 0)
    df7 = partidos.copy()
    df7['tarjetas'] = conteo.reindex(df7.index, fill_value=0)
    df7['partido'] = df7['seleccion_local'] + ' - ' + df7['seleccion_visitante']

    # box plot
    orden = ['grupos', 'dieciseisavos', 'octavos', 'cuartos',
             'semifinal', 'tercer puesto', 'final']
    fig7 = px.box(df7, x='ronda', y='tarjetas', points='all',
                  hover_name='partido', hover_data=['arbitro_partido'],
                  category_orders={'ronda': orden})
    st.plotly_chart(fig7, use_container_width=True)

    st.subheader('Índice de Intervención Arbitral')
    puntos = {'tarjeta amarilla': 1,'tarjeta roja': 3 , 'revision var': 1, 'gol': 0.2}
    ev = eventos.copy()
    ev['puntos'] = ev['tipo_evento'].map(puntos)
    indice = ev.groupby('index_partido')['puntos'].sum()

    df8 = partidos.copy()
    df8['indice'] = indice.reindex(df8.index , fill_value=0)
    df8['partido'] = df8['seleccion_local'] + '-' + df8['seleccion_visitante']

    ronda = st.selectbox('Ronda' , ['Todas'] + list(df8['ronda'].unique()) , key='a3_g8_ronda')
    equipos = sorted(set(df8['seleccion_local']) | set(df8['seleccion_visitante']))
    sel = st.selectbox('Selección', ['Todas'] + equipos, key='a3_g8_sel')
    if ronda != 'Todas':
        df8 = df8[df8['ronda'] == ronda]
    if sel != 'Todas':
        df8 = df8[(df8['seleccion_local'] == sel) | (df8['seleccion_visitante'] == sel)]


    media = df8.groupby('arbitro_partido')['indice'].mean()
    fig8 = px.scatter(df8, x='indice', y='arbitro_partido', hover_name='partido', height=900)
    fig8.add_scatter(x=media.values, y=media.index, mode='markers', name='Media')
    st.plotly_chart(fig8, use_container_width=True)


#========================  APLICACION  ========================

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
    analisis_1(partidos, eventos, jugadores)
with tab2:
    analisis_2(partidos, eventos, jugadores)
with tab3:
    analisis_3(partidos, eventos, jugadores)
