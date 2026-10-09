
 
import re
import pandas as pd
 
MOSTRAR_EXPLORACION = False
 
# APARTADO 1
partidos_raw = pd.read_csv("data/raw/matches_mundial2026.csv", sep=";")
eventos_raw = pd.read_csv("data/raw/2026match_register.csv", sep=";")
fases_raw = pd.read_csv("data/raw/tournament_stages.csv", sep=",")
estadios_raw = pd.read_csv("data/raw/worldcup_venues.csv", sep=";")
selecciones_raw = pd.read_csv("data/raw/2026nationalteams.csv", sep=",")
arbitros_raw = pd.read_csv("data/raw/index_referees.csv", sep=";")
squads_raw = pd.read_csv("data/raw/2026squads_and_players.csv", sep=";")
 
 
def explorar(df, nombre):
    """Exploración inicial de un DataFrame (Tema 3)."""
    print("=" * 70)
    print(nombre, df.shape)
    print(df.head())
    df.info()
    print(df.describe())
    print("Filas duplicadas:", df.duplicated().sum())
 
 
if MOSTRAR_EXPLORACION:
    explorar(partidos_raw, "partidos_raw")
    explorar(eventos_raw, "eventos_raw")
    explorar(fases_raw, "fases_raw")
    explorar(estadios_raw, "estadios_raw")
    explorar(selecciones_raw, "selecciones_raw")
    explorar(arbitros_raw, "arbitros_raw")
    explorar(squads_raw, "squads_raw")
 
    # Columnas de texto: valores distintos y frecuencia
    print(fases_raw["stage_name"].value_counts())
    print(estadios_raw["country"].value_counts())
    print(partidos_raw["result_type"].value_counts())
    print(partidos_raw["date"].unique())
    print(eventos_raw["event_type"].value_counts(dropna=False))
 

 
# APARTADO 2
fases = fases_raw.drop_duplicates(subset=["stage_id"]).copy()
fases["stage_name"] = fases["stage_name"].str.strip()
fases["ronda"] = fases["stage_name"].replace({
    "Group Stage": "grupos",
    "Round of 32": "dieciseisavos",
    "Round of 16": "octavos",
    "Quarter-finals": "cuartos",
    "Semi-finals": "semifinal",
    "Third-place match": "tercer puesto",
    "Final": "final",
})
fases = fases[["stage_id", "ronda"]]
 


estadios = estadios_raw.drop_duplicates(subset=["venue_id"]).copy()
estadios["country"] = estadios["country"].str.strip().str.upper()
estadios = estadios.rename(columns={"stadium_name": "estadio",
                                    "city": "ciudad_partido",
                                    "country": "pais_partido"})
estadios = estadios[["venue_id", "estadio", "ciudad_partido", "pais_partido"]]


arbitros = arbitros_raw.drop_duplicates(subset=["referee_id"])
arbitros = arbitros.rename(columns={"name": "arbitro_partido"})
arbitros = arbitros[["referee_id", "arbitro_partido"]]
 

selecciones = selecciones_raw.dropna(subset=["team_id"])
selecciones = selecciones.drop_duplicates(subset=["team_id"]).copy()
selecciones["team_id"] = selecciones["team_id"].astype(int)
selecciones["seleccion"] = selecciones["team_name"].str.strip()
selecciones = selecciones[["team_id", "seleccion"]]
 

nombres_jugadores = squads_raw.drop_duplicates(subset=["player_id"])
nombres_jugadores = nombres_jugadores.rename(columns={"player_name": "nombre_jugador"})
nombres_jugadores = nombres_jugadores[["player_id", "nombre_jugador"]]

 
# APARTADO 3
partidos = pd.merge(partidos_raw, fases, on="stage_id", how="left")
partidos = pd.merge(partidos, estadios, on="venue_id", how="left")
partidos = pd.merge(partidos, arbitros, on="referee_id", how="left")
 
partidos = pd.merge(partidos, selecciones, left_on="home_team_id",
                    right_on="team_id", how="left")
partidos = partidos.rename(columns={"seleccion": "seleccion_local"})
partidos = partidos.drop(columns="team_id")
 
partidos = pd.merge(partidos, selecciones, left_on="away_team_id",
                    right_on="team_id", how="left")
partidos = partidos.rename(columns={"seleccion": "seleccion_visitante"})
partidos = partidos.drop(columns="team_id")
 

partidos["prorroga"] = partidos["result_type"].replace({
    "Regular": "NO",
    "AET": "SI",
    "Penalties": "SI",
})
 
partidos = partidos.rename(columns={
    "match_id": "index_partido",
    "date": "fecha_partido",          
    "home_score": "marcador_local",
    "away_score": "marcador_visitante",
    "home_penalty_score": "penalty_local",
    "away_penalty_score": "penalty_visitante",
})
 

COLUMNAS_PARTIDOS = ["fecha_partido", "ronda", "estadio", "ciudad_partido",
                     "pais_partido", "seleccion_local", "seleccion_visitante",
                     "marcador_local", "marcador_visitante", "prorroga",
                     "penalty_local", "penalty_visitante", "arbitro_partido"]
partidos = partidos.set_index("index_partido")
partidos = partidos[COLUMNAS_PARTIDOS]

# APARTADO 4

partidos = partidos.drop_duplicates()
partidos = partidos.sort_index()
 
# --- Penaltis: nulos ---
# Si no hubo tanda el valor es nulo; el enunciado pide 0 si no aplica.
partidos["penalty_local"] = partidos["penalty_local"].fillna(0)
partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0)
 
# --- Penaltis: valores anómalos ---
# Exploración (describe): valores 20, 30 y 40, imposibles en una tanda.
# Contrastando con el registro de eventos (p.ej. partido 75: 3 y 4 penaltis
# marcados) se ve que están multiplicados por 10.
partidos.loc[partidos["penalty_local"] > 10, "penalty_local"] = \
    partidos["penalty_local"] / 10
partidos.loc[partidos["penalty_visitante"] > 10, "penalty_visitante"] = \
    partidos["penalty_visitante"] / 10
 
# --- Árbitro desconocido ---
# Exploración (info): un partido no tiene referee_id. No se puede imputar
# con ninguna técnica, así que se marca como dato inexistente.
partidos["arbitro_partido"] = partidos["arbitro_partido"].fillna("N/A")
 
# --- Tipos de datos ---
for col in ["marcador_local", "marcador_visitante",
            "penalty_local", "penalty_visitante"]:
    partidos[col] = partidos[col].astype(int)

