import pandas as pd

#Jugadores
df_jugadores = pd.read_csv("data/raw/2026squads_and_players.csv", sep=";")
df_jugadores = df_jugadores[["player_id", "team_id", "player_name","position", "club_team", "market_value_eur", "caps"]]
print(df_jugadores.head())
print(df_jugadores.shape)

#Estadisticas
df_stats = pd.read_csv("data/raw/2026player_stats.csv", sep=";")
df_stats = df_stats[["player_id", "matches_played", "minutes_played","goals", "assists", "shots", "yellow_cards","red_cards", "saves", "goals_conceded", "average_rating"]]
print(df_stats.head())
print(df_stats.shape)

#Selecciones
df_equipos = pd.read_csv("data/raw/2026nationalteams.csv")
#print(df_equipos["team_id"].duplicated().sum())
#print(df_equipos["team_id"].isna().sum())
#print(df_equipos[df_equipos["team_id"].duplicated(keep=False)].sort_values("team_id"))
df_equipos = df_equipos.drop_duplicates()
df_equipos = df_equipos.dropna(subset=["team_id"])
print(df_equipos.shape)

#Merges
df_total = pd.merge(df_jugadores, df_stats, on="player_id", how="left")

df_total = pd.merge(df_total, df_equipos[["team_id", "team_name"]],on="team_id", how="left")
print(df_total.shape)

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
print(df_total.columns.tolist())        