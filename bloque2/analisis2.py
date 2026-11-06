# bloque2/analisis2.py
import streamlit as st
import plotly.express as px
import pandas as pd


def mostrar(partidos:pd.DataFrame, eventos:pd.DataFrame, jugadores:pd.DataFrame):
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
    fig6 = px.scatter(df6, x='minutos_jugados', y='calificacion_media', size='valor_mercado',
                      color='marco', size_max=40, opacity=0.6,
                      color_discrete_map={'Ha marcado': 'red', 'No ha marcado': 'grey'},
                      hover_name='nombre_jugador', hover_data=['seleccion_nacional', 'posicion'])
    st.plotly_chart(fig6, width='stretch')





        
    
    



