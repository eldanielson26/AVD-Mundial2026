import streamlit as st
import plotly.express as px
import pandas as pd


def mostrar(partidos:pd.DataFrame, eventos:pd.DataFrame, jugadores:pd.DataFrame):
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
    st.plotly_chart(fig7, width='stretch')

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
    st.plotly_chart(fig8)