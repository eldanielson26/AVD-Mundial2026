# bloque2/analisis2.py
import streamlit as st
import plotly.express as px
import pandas as pd


def mostrar(partidos:pd.DataFrame, eventos:pd.DataFrame, jugadores:pd.DataFrame):
    st.subheader("Valor de mercado vs calificación media")                      # PASO 1: Título

    df4 = jugadores.reset_index()                                               # PASO 2: Preparación de datos
    mascara = (df4["minutos_jugados"] >= 180) & (df4["valor_mercado"] > 0)
    df4 = df4[mascara]

    c1, c2, c3 = st.columns(3)                                                  # PASO 3: Selectores
    sel = c1.multiselect("Selección", sorted(df4["seleccion_nacional"].unique()), key="a2_g4_sel") # la key la ponemos para que si hay más de un widget con la misma etiqeta no de error
    pos = c2.multiselect("Posición", sorted(df4["posicion"].unique()), key="a2_g4_pos") #para señalar opciones
    pj_min, pj_max = int(df4["partidos_jugados"].min()), int(df4["partidos_jugados"].max()) 
    pj = c3.slider("Partidos jugados", pj_min, pj_max, (pj_min, pj_max), key="a2_g4_pj") #barra deslizante

    mascara = df4["partidos_jugados"].between(*pj)                              # PASO 4: Aplicación de filtros
    if sel:
        mascara = mascara & df4["seleccion_nacional"].isin(sel)
    if pos:
        mascara = mascara & df4["posicion"].isin(pos)
    df4 = df4[mascara]

    fig4 = px.scatter(df4, x="valor_mercado", y="calificacion_media", color="posicion",   # PASO 5: Dibujar
                      hover_name="nombre_jugador", hover_data=["seleccion_nacional", "partidos_jugados"],
                      labels={"valor_mercado": "Valor de mercado",
                              "calificacion_media": "Calificación media",
                              'seleccion_nacional': 'Selección nacional',
                              'partidos_jugados':'Partidos jugados'})
    st.plotly_chart(fig4)

    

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
    metrica = st.selectbox('Métrica', ['indice_rendimiento'] + metricas, key='a2_g5_metrica')

    top = df5.dropna(subset=[metrica]).sort_values(metrica, ascending=metrica in menos_es_mejor).head(15)

    fig5 = px.bar(top, x=metrica, y='nombre_jugador', orientation='h',
                  color='posicion', text='rank_valor')
    fig5.update_yaxes(autorange='reversed')
    st.plotly_chart(fig5, width='stretch')

    # gráfico 6
    st.subheader('Minutos, clasificación y valor de mercado')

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
    fig6 = px.scatter(df6, x='minutos_jugados', y='calificacion_media', size='valor_mercado',# esto es lo que hace que sea de burbujas
                      color='marco', size_max=40, opacity=0.6,
                      color_discrete_map={'Ha marcado': 'red', 'No ha marcado': 'grey'},
                      hover_name='nombre_jugador', hover_data=['seleccion_nacional', 'posicion'])
    st.plotly_chart(fig6, width='stretch')


    







        
    
    



