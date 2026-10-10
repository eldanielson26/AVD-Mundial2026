"""
Bloque 1 - Construccion de los DataFrames 'partidos', 'eventos' y 'jugadores' (Mundial 2026)
Adquisicion y Visualizacion de Datos - IMAT
Autores: Daniel Rueda Dujovne y Yago Rodríguez Goday

Ejecutar desde la raiz del repositorio: python bloque1/bloque1.py
Requiere: pandas, scikit-learn y openpyxl
"""

import re
import pandas as pd
from sklearn.linear_model import LinearRegression

#Si se pone a True se imprime la exploracion inicial de todos los datasets
MOSTRAR_EXPLORACION = False

#Carga de los datasets originales
partidos_raw = pd.read_csv("data/raw/matches_mundial2026.csv", sep=";")
eventos_raw = pd.read_csv("data/raw/2026match_register.csv", sep=";")
fases_raw = pd.read_csv("data/raw/tournament_stages.csv", sep=",")
estadios_raw = pd.read_csv("data/raw/worldcup_venues.csv", sep=";")
selecciones_raw = pd.read_csv("data/raw/2026nationalteams.csv", sep=",")
arbitros_raw = pd.read_csv("data/raw/index_referees.csv", sep=";")
squads_raw = pd.read_csv("data/raw/2026squads_and_players.csv", sep=";")
stats_raw = pd.read_csv("data/raw/2026player_stats.csv", sep=";")

#Exploracion inicial de tamaño, tipos, estadisticos y duplicados de cada dataset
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
    explorar(stats_raw, "stats_raw")

    print(fases_raw["stage_name"].value_counts())
    print(estadios_raw["country"].value_counts())
    print(partidos_raw["result_type"].value_counts())
    print(partidos_raw["date"].unique())
    print(eventos_raw["event_type"].value_counts(dropna=False))


#=========================  TABLAS AUXILIARES  =========================

#Hay 2 filas repetidas identicas y traducimos el nombre de cada ronda al español
#print(fases_raw[fases_raw.duplicated(keep=False)])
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

#Hay 3 filas repetidas identicas, en country aparece una vez "usa" en minuscula,
#por lo que lo pasamos todo a mayusculas para un analisis mas sencillo
#print(estadios_raw["country"].value_counts())
estadios = estadios_raw.drop_duplicates().copy()
estadios["country"] = estadios["country"].str.strip().str.upper()
estadios = estadios.rename(columns={"stadium_name": "estadio", "city": "ciudad_partido", "country": "pais_partido"})
estadios = estadios[["venue_id", "estadio", "ciudad_partido", "pais_partido"]]

#Hay 6 filas repetidas identicas
#print(arbitros_raw[arbitros_raw.duplicated(keep=False)])
arbitros = arbitros_raw.drop_duplicates()
arbitros = arbitros.rename(columns={"name": "arbitro_partido"})
arbitros = arbitros[["referee_id", "arbitro_partido"]]

#Hay 7 filas sin team_id, que no se pueden cruzar con nada, y tambien 8 filas repetidas
#print(selecciones_raw["team_id"].isna().sum())
#print(selecciones_raw.dropna(subset=["team_id"]).duplicated().sum())
selecciones = selecciones_raw.dropna(subset=["team_id"])
selecciones = selecciones.drop_duplicates().copy()
selecciones["team_id"] = selecciones["team_id"].astype(int)
selecciones["seleccion"] = selecciones["team_name"].str.strip()
mapa_selecciones = selecciones.set_index("team_id")["seleccion"]

#7 jugadores vienen como "Mc" en squads, asi que recuperamos su nombre completo del fichero de estadisticas
#print(squads_raw[squads_raw["player_name"] == "Mc"])
nombres_jugadores = squads_raw.rename(columns={"player_name": "nombre_jugador"})
nombres_jugadores = nombres_jugadores[["player_id", "nombre_jugador"]]
nombres_stats = stats_raw.set_index("player_id")["player_name"]
truncados = nombres_jugadores["nombre_jugador"] == "Mc"
nombres_jugadores.loc[truncados, "nombre_jugador"] = nombres_jugadores.loc[truncados, "player_id"].map(nombres_stats)
mapa_jugadores = nombres_jugadores.set_index("player_id")["nombre_jugador"]


#=========================  PARTIDOS  =========================

#Hay 6 filas repetidas identicas en el csv de partidos original
#print(partidos_raw.duplicated().sum())
partidos = partidos_raw.drop_duplicates()

#Añadimos fase, estadio y arbitro por sus ids
partidos = pd.merge(partidos, fases, on="stage_id", how="left")
partidos = pd.merge(partidos, estadios, on="venue_id", how="left")
partidos = pd.merge(partidos, arbitros, on="referee_id", how="left")
#print(partidos.isna().sum())

#Las selecciones local y visitante salen de la misma tabla, asi que utilizamos map
partidos["seleccion_local"] = partidos["home_team_id"].map(mapa_selecciones)
partidos["seleccion_visitante"] = partidos["away_team_id"].map(mapa_selecciones)

#Hubo prorroga si el partido acabo en la prorroga o en la tanda de penaltis
#print(partidos_raw["result_type"].value_counts())
partidos["prorroga"] = partidos["result_type"].replace({"Regular": "NO", "AET": "SI", "Penalties": "SI"})

#Renombramos y nos quedamos solo con las 13 columnas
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

#Solo 4 partidos fueron a la tanda y el resto vienen vacios
partidos["penalty_local"] = partidos["penalty_local"].fillna(0)
partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0)

#En los 4 partidos con tanda de penaltis aparecen valores como 20, 30 y 40, lo cual es imposible en una tanda.
#Viendo el registro de eventos se puede ver que estan multiplicados por 10
#print(partidos[["penalty_local", "penalty_visitante"]].describe())
penaltis_local_x10 = partidos["penalty_local"] > 10
partidos.loc[penaltis_local_x10, "penalty_local"] = partidos.loc[penaltis_local_x10, "penalty_local"] / 10

penaltis_visitante_x10 = partidos["penalty_visitante"] > 10
partidos.loc[penaltis_visitante_x10, "penalty_visitante"] = partidos.loc[penaltis_visitante_x10, "penalty_visitante"] / 10

#Un partido viene sin referee_id, no podemos saber quien era el arbitro, asi que lo marcamos como desconocido
#print(partidos[partidos["arbitro_partido"].isna()])
partidos["arbitro_partido"] = partidos["arbitro_partido"].fillna("Desconocido")

enteras_partidos = ["marcador_local", "marcador_visitante", "penalty_local", "penalty_visitante"]
partidos[enteras_partidos] = partidos[enteras_partidos].astype(int)

#Las fechas vienen en 10 formatos distintos, con expresiones regulares identificamos cada
#patron, sacamos dia, mes y año, y las dejamos todas como dd/mes/aa
#print(partidos_raw["date"].unique())
meses = {6: "junio", 7: "julio"}
meses_texto = {"june": 6, "jun": 6, "junio": 6, "july": 7, "jul": 7, "julio": 7}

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

    #Si no encaja con ningun patron se devuelve tal cual
    return texto

partidos["fecha_partido"] = partidos["fecha_partido"].apply(normalizar_fecha)
#print(partidos["fecha_partido"].unique())


#=========================  EVENTOS  =========================

#Hay 20 filas identicas enteras
#print(eventos_raw.duplicated().sum())
eventos = eventos_raw.drop_duplicates().copy()

#10 filas vacias salvo el event_id, no son imputables
#print(eventos[eventos["match_id"].isna()])
eventos = eventos.dropna(subset=["match_id"])

#Minutos negativos o mayores de 121 a NaN para imputarlos. El 121 es la tanda de penaltis
#print(eventos["minute"].describe())
#print(eventos[eventos["minute"] == 121]["event_type"].value_counts())
minutos_imposibles = (eventos["minute"] < 0) | (eventos["minute"] > 121)
eventos.loc[minutos_imposibles, "minute"] = pd.NA

#Hay 5 event_id repetidos con el minuto bueno en una copia y el absurdo en otra, nos quedamos con la buena
#print(eventos[eventos["event_id"].duplicated(keep=False)].sort_values("event_id"))
eventos = eventos.sort_values("minute")
eventos = eventos.drop_duplicates(subset=["event_id"], keep="first")

#Un mismo gol registrado con dos event_id distintos
columnas_evento = ["match_id", "minute", "event_type", "team_id", "player_id"]
#print(eventos[eventos.duplicated(subset=columnas_evento, keep=False)])
eventos = eventos.drop_duplicates(subset=columnas_evento)
eventos = eventos.sort_values("event_id")

#Traducimos el tipo de evento y unificamos "VAR Review" y "Review VAR", que son lo mismo
#print(eventos["event_type"].value_counts(dropna=False))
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

eventos["nombre_jugador"] = eventos["player_id"].map(mapa_jugadores)
eventos["seleccion_evento"] = eventos["team_id"].map(mapa_selecciones)
#print(eventos[["tipo_evento", "nombre_jugador", "seleccion_evento"]].isna().sum())

#Interpolamos el minuto dentro de cada partido. El bfill cubre los huecos al inicio del partido
#print(eventos["minute"].isna().sum())
eventos["minute"] = (eventos.groupby("match_id")["minute"].apply(lambda x: x.interpolate("linear").bfill()).reset_index(level=0, drop=True))

eventos = eventos.rename(columns={"minute": "minuto_evento", "match_id": "index_partido"})

#Redondeamos antes de pasar a entero porque la interpolacion deja decimales
eventos["minuto_evento"] = eventos["minuto_evento"].round().astype(int)
eventos["index_partido"] = eventos["index_partido"].astype(int)

#Indice desde 1, el event_id original tiene huecos de las filas eliminadas
eventos.index = range(1, len(eventos) + 1)
eventos.index.name = "index_evento"

columnas_eventos = ["minuto_evento", "index_partido", "nombre_jugador",
                    "tipo_evento", "seleccion_evento"]
eventos = eventos[columnas_eventos]


#=========================  JUGADORES  =========================

#Datos de la convocatoria y estadisticas del torneo de cada jugador
df_jugadores = squads_raw[["player_id", "team_id", "position", "club_team", "market_value_eur", "caps"]]
df_stats = stats_raw[["player_id", "matches_played", "minutes_played", "goals", "assists", "shots",
                      "yellow_cards", "red_cards", "saves", "goals_conceded", "average_rating"]]
df_total = pd.merge(df_jugadores, df_stats, on="player_id", how="left")

#Nombre (con los "Mc" ya corregidos) y seleccion, reutilizando las tablas auxiliares
df_total["nombre_jugador"] = df_total["player_id"].map(mapa_jugadores)
df_total["seleccion_nacional"] = df_total["team_id"].map(mapa_selecciones)

#Renombrar variables
df_total = df_total.rename(columns={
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
columnas_stats = ["goles", "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas", "paradas", "goles_concedidos"]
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

#Preparamos las correlaciones para la imputacion por regresion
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
modelo_campo.fit(df_total.loc[entrenar_campo, pred_campo], df_total.loc[entrenar_campo, "calificacion_media"])
df_total.loc[imputar_campo, "calificacion_media"] = modelo_campo.predict(df_total.loc[imputar_campo, pred_campo])
#print(round(modelo_campo.score(df_total.loc[entrenar_campo, pred_campo], df_total.loc[entrenar_campo, "calificacion_media"]), 3))
#print(imputar_campo.sum())

#Imputacion por regresion de los porteros
pred_gk = ["paradas", "goles_concedidos", "tarjetas_amarillas", "minutos_jugados"]

entrenar_gk = porteros & df_total["calificacion_media"].notna()
imputar_gk = porteros & jugaron & df_total["calificacion_media"].isna()

modelo_gk = LinearRegression()
modelo_gk.fit(df_total.loc[entrenar_gk, pred_gk], df_total.loc[entrenar_gk, "calificacion_media"])
df_total.loc[imputar_gk, "calificacion_media"] = modelo_gk.predict(df_total.loc[imputar_gk, pred_gk])
#print(round(modelo_gk.score(df_total.loc[entrenar_gk, pred_gk], df_total.loc[entrenar_gk, "calificacion_media"]), 3))
#print(imputar_gk.sum())

#Los 213 jugadores sin minutos se quedan sin nota: si no han jugado no hay rendimiento que valorar

enteras_jugadores = ["goles", "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas", "paradas", "goles_concedidos"]
df_total[enteras_jugadores] = df_total[enteras_jugadores].round().astype(int)
df_total["valor_mercado"] = df_total["valor_mercado"].round(2)
df_total["calificacion_media"] = df_total["calificacion_media"].round(2)
#print(df_total.dtypes)

#Ordenamos las columnas como pide el enunciado
columnas_jugadores = ["seleccion_nacional", "club_jugador", "partidos_seleccion", "posicion",
                      "valor_mercado", "partidos_jugados", "minutos_jugados", "goles",
                      "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas",
                      "paradas", "goles_concedidos", "calificacion_media"]
jugadores = df_total[columnas_jugadores]


#=========================  EXPORTACION  =========================

#Exportamos con los nombres exactos que pide el enunciado
partidos.to_excel("bloque1/partidosWC26.xlsx")
eventos.to_excel("bloque1/eventosWC26.xlsx")
jugadores.to_excel("bloque1/jugadoresWC2026.xlsx")
print("Exportados partidosWC26.xlsx, eventosWC26.xlsx y jugadoresWC2026.xlsx en bloque1/")
