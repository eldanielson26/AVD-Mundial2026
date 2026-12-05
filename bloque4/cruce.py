import pandas as pd
import unicodedata

GRANDES = ["LaLiga", "Premier League", "Bundesliga", "Serie A", "Ligue 1"]

jugadores = pd.read_excel("bloque1/jugadoresWC2026.xlsx", index_col=0)
api = pd.read_csv("bloque4/jugadores_api.csv")


def normalizar(nombre):
    texto = str(nombre).lower().strip()
    # Separa cada letra de su tilde y se queda solo con la letra
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    # Se queda con el primer nombre y el ultimo apellido
    partes = texto.split()
    if len(partes) >= 2:
        return partes[0] + " " + partes[-1]
    return texto


jugadores["clave"] = [normalizar(n) for n in jugadores.index]
jugadores = jugadores.reset_index()
api["clave"] = api["nombre_api"].apply(normalizar)

# Control de calidad: claves que apuntan a jugadores distintos
colisiones = api.groupby("clave")["fecha_nacimiento"].nunique()
print("Claves con mas de una fecha distinta:", (colisiones > 1).sum())

# 1) Fecha de nacimiento: se busca en TODAS las competiciones
fechas = api.drop_duplicates(subset="clave")[["clave", "fecha_nacimiento"]]
jugadores = jugadores.merge(fechas, on="clave", how="left")

# 2) Liga: se busca solo en las cinco grandes
grandes = api[api["competicion"].isin(GRANDES)]
grandes = grandes.drop_duplicates(subset="clave")[["clave", "competicion"]]
grandes = grandes.rename(columns={"competicion": "liga"})
jugadores = jugadores.merge(grandes, on="clave", how="left")
jugadores["liga"] = jugadores["liga"].fillna("Otra liga")

print("Con fecha de nacimiento:", jugadores["fecha_nacimiento"].notna().sum())
print(jugadores["liga"].value_counts())


claves_colision = set(colisiones[colisiones > 1].index)
afectados = jugadores["clave"].isin(claves_colision).sum()
print("Jugadores del Mundial sobre clave ambigua:", afectados)

jugadores.to_csv("bloque4/jugadores_mundial_api.csv", index=False)