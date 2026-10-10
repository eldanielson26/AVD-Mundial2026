"""
Bloque 1 - Construccion del DataFrame 'jugadores' (Mundial 2026)
Adquisicion y Visualizacion de Datos - IMAT
Autores: Daniel Rueda Dujovne y Yago Rodríguez Goday

Ejecutar desde la raiz del repositorio: python bloque1/jugadores.py
Requiere: pandas, scikit-learn y openpyxl
"""

import pandas as pd
from sklearn.linear_model import LinearRegression

#Jugadores
df_jugadores = pd.read_csv("data/raw/2026squads_and_players.csv", sep=";")
df_jugadores = df_jugadores[["player_id", "team_id", "player_name","position", "club_team", "market_value_eur", "caps"]]



#Estadisticas
df_stats = pd.read_csv("data/raw/2026player_stats.csv", sep=";")
df_stats = df_stats[["player_id", "player_name", "matches_played", "minutes_played","goals", "assists", "shots", "yellow_cards","red_cards", "saves", "goals_conceded", "average_rating"]]
df_stats = df_stats.rename(columns={"player_name": "nombre_stats"})



#Selecciones
df_equipos = pd.read_csv("data/raw/2026nationalteams.csv")
#print(df_equipos["team_id"].duplicated().sum())
#print(df_equipos["team_id"].isna().sum())
#print(df_equipos[df_equipos["team_id"].duplicated(keep=False)].sort_values("team_id"))
df_equipos = df_equipos.drop_duplicates()
df_equipos = df_equipos.dropna(subset=["team_id"])

#Merges
df_total = pd.merge(df_jugadores, df_stats, on="player_id", how="left")
df_total.loc[df_total["player_name"] == "Mc", "player_name"] = df_total["nombre_stats"]
df_total = df_total.drop(columns=["nombre_stats"])

df_total = pd.merge(df_total, df_equipos[["team_id", "team_name"]],on="team_id", how="left")


#Renombrar variables
df_total = df_total.rename(columns={
    "player_name": "nombre_jugador",
    "team_name": "seleccion_nacional",
    "club_team": "club_jugador",
    "caps": "partidos_seleccion",
    "position": "posicion",
    "market_value_eur": "valor_mercado",
    "matches_played": "partidos_jugados",
    "minutes_played": "minutos_jugados",
    "goals": "goles",
    "assists": "asistencias",
    "shots": "tiros",
    "yellow_cards": "tarjetas_amarillas",
    "red_cards": "tarjetas_rojas",
    "saves": "paradas",
    "goals_conceded": "goles_concedidos",
    "average_rating": "calificacion_media",
})

#Convertir nombre_jugador en índice y borrar player_id y team_id
df_total = df_total.set_index("nombre_jugador")
df_total = df_total.drop(columns=["player_id", "team_id"])
#Hay dos jugadores distintos llamados Ali Ahmed, el indice no es unico porque el enunciado pide el nombre como indice
#print(df_total.index.duplicated().sum()) 
#print(df_total[df_total.index.duplicated(keep=False)].sort_index())
#print(df_total.dtypes) 

nulos = df_total["goles"].isna()
#print(nulos.sum())
#print(df_total.loc[nulos, ["partidos_jugados", "minutos_jugados", "posicion"]].describe())

#Los jugadores que no han jugado ni un minuto, ponemos todas sus estadisticas a 0 porque es imposible que hayan hecho nada
sin_jugar = df_total["minutos_jugados"] == 0
columnas_stats = ["goles", "asistencias", "tiros", "tarjetas_amarillas","tarjetas_rojas", "paradas", "goles_concedidos"]
df_total.loc[sin_jugar, columnas_stats] = df_total.loc[sin_jugar, columnas_stats].fillna(0)
#print(df_total.isna().sum())

#A los jugadores que no son porteros les ponemos en 0 los valores de goles_concedidos y paradas, ya que no tiene sentido que tengan un valor > 0
jugador_campo = df_total["posicion"] != "GK"
df_total.loc[jugador_campo, ["goles_concedidos", "paradas"]] = df_total.loc[jugador_campo, ["goles_concedidos", "paradas"]].fillna(0)
#print(df_total.isna().sum())

#Imputamos los tiros con la mediana de su posicion, calculada solo con los que jugaron
#para que los 213 que no jugaron, con tiros=0, no afecten a la mediana
jugaron = df_total["minutos_jugados"] > 0
mediana_tiros = df_total.loc[jugaron].groupby("posicion")["tiros"].median()
#print(mediana_tiros)
df_total["tiros"] = df_total["tiros"].fillna(df_total["posicion"].map(mediana_tiros))

#Hacemos lo mismo que en el paso anterior para el valor_mercado pero esta vez con la media del precio de los jugadores de su selección
media_valor = df_total.groupby("seleccion_nacional")["valor_mercado"].transform("mean")
df_total["valor_mercado"] = df_total["valor_mercado"].fillna(media_valor)

    
#18 jugadores que jugaron 1 o 2 minutos traen nota 0, que es como la fuente marca "sin nota".
#Los pasamos a NaN para que no sesguen la regresion y se imputen con ella
#print(df_total.loc[df_total["calificacion_media"] == 0, "minutos_jugados"].value_counts())
df_total.loc[df_total["calificacion_media"] == 0, "calificacion_media"] = pd.NA

#Preparamos las correalciones para la imputacion por regresion
porteros = df_total["posicion"] == "GK"
cols = ["calificacion_media", "goles", "asistencias", "tarjetas_amarillas",
        "tarjetas_rojas", "paradas", "goles_concedidos", "minutos_jugados"]

#print("JUGADORES DE CAMPO")
#print(df_total.loc[jugador_campo, cols].corr()["calificacion_media"].round(3))
#print("PORTEROS")
#print(df_total.loc[porteros, cols].corr()["calificacion_media"].round(3))

#Imputacion por regresion de los jugadores de campo
pred_campo = ["goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas", "minutos_jugados"]

entrenar_campo = jugador_campo & df_total["calificacion_media"].notna()
imputar_campo = jugador_campo & jugaron & df_total["calificacion_media"].isna() 

modelo_campo = LinearRegression()
modelo_campo.fit(df_total.loc[entrenar_campo, pred_campo],df_total.loc[entrenar_campo, "calificacion_media"])
df_total.loc[imputar_campo, "calificacion_media"] = modelo_campo.predict(df_total.loc[imputar_campo, pred_campo])
#print(round(modelo_campo.score(df_total.loc[entrenar_campo, pred_campo],df_total.loc[entrenar_campo, "calificacion_media"]), 3))
#print(imputar_campo.sum())

#Imputacion por regresion de los porteros
pred_gk = ["paradas", "goles_concedidos", "tarjetas_amarillas", "minutos_jugados"]

entrenar_gk = porteros & df_total["calificacion_media"].notna()
imputar_gk = porteros & jugaron & df_total["calificacion_media"].isna()

modelo_gk = LinearRegression()
modelo_gk.fit(df_total.loc[entrenar_gk, pred_gk],df_total.loc[entrenar_gk, "calificacion_media"])
df_total.loc[imputar_gk, "calificacion_media"] = modelo_gk.predict(df_total.loc[imputar_gk, pred_gk])
#Los 213 jugadores sin minutos se quedan sin nota: si no han jugado no hay rendimiento que valorar
#print(round(modelo_gk.score(df_total.loc[entrenar_gk, pred_gk],df_total.loc[entrenar_gk, "calificacion_media"]), 3))
#print(imputar_gk.sum())


enteras = ["goles", "asistencias", "tiros", "tarjetas_amarillas","tarjetas_rojas", "paradas", "goles_concedidos"]
df_total[enteras] = df_total[enteras].round().astype(int)
df_total["valor_mercado"] = df_total["valor_mercado"].round(2)
df_total["calificacion_media"] = df_total["calificacion_media"].round(2)
#print(df_total.dtypes)

#Renombramos a jugadores como pide el enunciado y exportamos a Excel
columnas_jugadores = ["seleccion_nacional", "club_jugador", "partidos_seleccion", "posicion",
                      "valor_mercado", "partidos_jugados", "minutos_jugados", "goles",
                      "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas",
                      "paradas", "goles_concedidos", "calificacion_media"]
jugadores = df_total[columnas_jugadores]
jugadores.to_excel("bloque1/jugadoresWC2026.xlsx")
print("Exportado a bloque1/jugadoresWC2026.xlsx")