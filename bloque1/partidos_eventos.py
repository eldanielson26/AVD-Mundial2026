import pandas as pd
import re

MOSTRAR_EXPLORACION = False

partidos_raw = pd.read_csv("data/raw/matches_mundial2026.csv", sep=";")
eventos_raw = pd.read_csv("data/raw/2026match_register.csv", sep=";")
fases_raw = pd.read_csv("data/raw/tournament_stages.csv", sep=",")
estadios_raw = pd.read_csv("data/raw/worldcup_venues.csv", sep=";")
selecciones_raw = pd.read_csv("data/raw/2026nationalteams.csv", sep=",")
arbitros_raw = pd.read_csv("data/raw/index_referees.csv", sep=";")
squads_raw = pd.read_csv("data/raw/2026squads_and_players.csv", sep=";")
stats_raw = pd.read_csv("data/raw/2026player_stats.csv", sep=";")


def explorar(df, nombre):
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
 
    print(fases_raw["stage_name"].value_counts())
    print(estadios_raw["country"].value_counts())
    print(partidos_raw["result_type"].value_counts())
    print(partidos_raw["date"].unique())
    print(eventos_raw["event_type"].value_counts(dropna=False))
 
partidos_raw = partidos_raw.drop_duplicates()

fases = fases_raw.drop_duplicates().copy()
fases["stage_name"] = fases["stage_name"].str.strip()
fases["ronda"] = fases["stage_name"].replace({
    "Group Stage": "grupos",
    "Round of 32": "dieciseisavos",
    "Round of 16": "octavos",
    "Quarter-finals": "cuartos",
    "Semi-finals": "semifinal",
    "Third-place match": "tercer puesto",
    "Final": "final"
})
fases = fases[["stage_id", "ronda"]]
 


estadios = estadios_raw.drop_duplicates().copy()
estadios["country"] = estadios["country"].str.strip().str.upper()
estadios = estadios.rename(columns={"stadium_name": "estadio","city": "ciudad_partido","country": "pais_partido"})
estadios = estadios[["venue_id", "estadio", "ciudad_partido", "pais_partido"]]


arbitros = arbitros_raw.drop_duplicates()
arbitros = arbitros.rename(columns={"name": "arbitro_partido"})
arbitros = arbitros[["referee_id", "arbitro_partido"]]
 

selecciones = selecciones_raw.dropna(subset=["team_id"])
selecciones = selecciones.drop_duplicates().copy()
selecciones["team_id"] = selecciones["team_id"].astype(int)
selecciones["seleccion"] = selecciones["team_name"].str.strip()
selecciones = selecciones[["team_id", "seleccion"]]
 

nombres_jugadores = squads_raw.rename(columns={"player_name": "nombre_jugador"})
nombres_jugadores = nombres_jugadores[["player_id", "nombre_jugador"]]
nombres_stats = stats_raw.set_index("player_id")["player_name"]
truncados = nombres_jugadores["nombre_jugador"] == "Mc"
nombres_jugadores.loc[truncados, "nombre_jugador"] = nombres_jugadores.loc[truncados, "player_id"].map(nombres_stats)

partidos = pd.merge(partidos_raw, fases, on="stage_id", how="left")
partidos = pd.merge(partidos, estadios, on="venue_id", how="left")
partidos = pd.merge(partidos, arbitros, on="referee_id", how="left")
 
partidos = pd.merge(partidos, selecciones, left_on="home_team_id",right_on="team_id", how="left")
mapa_selecciones = selecciones.set_index("team_id")["seleccion"]
partidos["seleccion_local"] = partidos["home_team_id"].map(mapa_selecciones)
partidos["seleccion_visitante"] = partidos["away_team_id"].map(mapa_selecciones)
 

partidos["prorroga"] = partidos["result_type"].replace({"Regular": "NO","AET": "SI","Penalties": "SI"})
partidos = partidos.rename(columns={
    "match_id": "index_partido",
    "date": "fecha_partido",          
    "home_score": "marcador_local",
    "away_score": "marcador_visitante",
    "home_penalty_score": "penalty_local",
    "away_penalty_score": "penalty_visitante"
})
 

columnas_partidos = ["fecha_partido", "ronda", "estadio", "ciudad_partido",
                     "pais_partido", "seleccion_local", "seleccion_visitante",
                     "marcador_local", "marcador_visitante", "prorroga",
                     "penalty_local", "penalty_visitante", "arbitro_partido"]
partidos = partidos.set_index("index_partido")
partidos = partidos[columnas_partidos]


partidos = partidos.sort_index()
partidos["penalty_local"] = partidos["penalty_local"].fillna(0)
partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0)

penaltis_local_x10 = partidos["penalty_local"] > 10
partidos.loc[penaltis_local_x10, "penalty_local"] = partidos.loc[penaltis_local_x10, "penalty_local"] / 10

penaltis_visitante_x10 = partidos["penalty_visitante"] > 10
partidos.loc[penaltis_visitante_x10, "penalty_visitante"] = partidos.loc[penaltis_visitante_x10, "penalty_visitante"] / 10

partidos["arbitro_partido"] = partidos["arbitro_partido"].fillna("N/A")
 
enteras = ["marcador_local", "marcador_visitante", "penalty_local", "penalty_visitante"]
partidos[enteras] = partidos[enteras].astype(int)

meses = {6: "junio", 7: "julio"}
meses_texto = {"june": 6, "jun": 6, "junio": 6,"july": 7, "jul": 7, "julio": 7}

def normalizar_fecha(texto):
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})T", texto)
    if m:
        año, mes, dia = m.group(1), int(m.group(2)), int(m.group(3))
        return f"{dia:02d}/{meses[mes]}/{año[-2:]}"

    m = re.match(r"^(\d{2})[./-](\d{2})[.\-/](\d{4})$", texto)
    if m:
        año = m.group(3)
        if int(m.group(2)) in (6, 7):
            dia, mes = int(m.group(1)), int(m.group(2))
        else:
            mes, dia = int(m.group(1)), int(m.group(2))
        return f"{dia:02d}/{meses[mes]}/{año[-2:]}"
        
    
    m = re.match(r"^(\d{4})(\d{2})(\d{2})$", texto)
    if m:
        año, mes, dia = m.group(1), int(m.group(2)), int(m.group(3))
        return f"{dia:02d}/{meses[mes]}/{año[-2:]}"

    m = re.match(r"^(\d{1,2})(?:-| de | )([A-Za-z]+)(?:-| de | )(\d{2,4})$", texto)
    if m:
        dia, mes, año = int(m.group(1)), m.group(2), m.group(3)
        mes = meses_texto[mes.lower()]
        return f"{dia:02d}/{meses[mes]}/{año[-2:]}"
    
    m = re.match(r"^([A-Za-z]+) (\d{1,2}),? (\d{4})$", texto)
    if m:
        mes, dia, año = m.group(1), int(m.group(2)), m.group(3)
        mes = meses_texto[mes.lower()]
        return f"{dia:02d}/{meses[mes]}/{año[-2:]}"
    return texto

partidos["fecha_partido"] = partidos["fecha_partido"].apply(normalizar_fecha)

eventos = eventos_raw.drop_duplicates().copy()
eventos = eventos.dropna(subset=["match_id"])

minutos_imposibles = (eventos["minute"] < 0) | (eventos["minute"] > 121)
eventos.loc[minutos_imposibles, "minute"] = pd.NA

eventos = eventos.sort_values("minute")
eventos = eventos.drop_duplicates(subset=["event_id"], keep="first")

columnas_evento = ["match_id", "minute", "event_type", "team_id", "player_id"]
eventos = eventos.drop_duplicates(subset=columnas_evento)
eventos = eventos.sort_values("event_id")

eventos["tipo_evento"] = eventos["event_type"].replace({
    "Goal": "gol",
    "Assist": "asistencia",
    "Yellow Card": "tarjeta amarilla",
    "Red Card": "tarjeta roja",
    "Penalty Shootout Goal": "penalty marcado",
    "Penalty Shootout Miss": "penalty fallado",
    "VAR Review": "revision var",
    "Review VAR": "revision var",
})

mapa_jugadores = nombres_jugadores.set_index("player_id")["nombre_jugador"]
eventos["nombre_jugador"] = eventos["player_id"].map(mapa_jugadores)
eventos["seleccion_evento"] = eventos["team_id"].map(mapa_selecciones)

eventos["minute"] = (eventos.groupby("match_id")["minute"].apply(lambda x: x.interpolate("linear").bfill()).reset_index(level=0, drop=True))

eventos = eventos.rename(columns={"minute": "minuto_evento", "match_id": "index_partido"})

eventos["minuto_evento"] = eventos["minuto_evento"].round().astype(int)
eventos["index_partido"] = eventos["index_partido"].astype(int)

eventos.index = range(1, len(eventos) + 1)
eventos.index.name = "index_evento"

columnas_eventos = ["minuto_evento", "index_partido", "nombre_jugador",
                    "tipo_evento", "seleccion_evento"]
eventos = eventos[columnas_eventos]

partidos.to_excel("bloque1/partidosWC26.xlsx")
eventos.to_excel("bloque1/eventosWC26.xlsx")
