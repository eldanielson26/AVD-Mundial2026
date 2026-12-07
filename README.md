# Proyecto Colaborativo — Análisis del Mundial 2026

Asignatura: Adquisición y Visualización de Datos
Grado en Ingeniería Matemática e Inteligencia Artificial (IMAT) — Universidad Pontificia Comillas (ICAI)
Curso 2026/2027

## Integrantes
- Daniel Rueda Dujovne
- Yago Rodriguez Goday

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `data/raw/` | Datasets originales en .csv, sin modificar |
| `bloque1/` | Limpieza, tratamiento e imputación. Entrega 12/10 |
| `bloque2/` | Análisis y visualizaciones con Plotly y Streamlit. Entrega 06/11 |
| `bloque3/` | Cuadro de mando en Power BI. Entrega 22/11 |
| `bloque4/` | Extracción vía API y mapa de estadios. Entrega 10/12 |

## Cómo ejecutar

Todos los scripts usan rutas relativas a la raíz del repositorio y se lanzan desde ella:

```
python bloque1/bloque1.py
streamlit run bloque2/bloque2.py
```

El Bloque 4 es un cuaderno (`bloque4/bloque4.ipynb`) que se abre con Jupyter o con VS Code.

**Requisitos:** `pandas`, `openpyxl`, `plotly`, `streamlit`, `scikit-learn` y `requests`.

Las celdas del Bloque 4 que consultan la API de football-data.org necesitan una clave
personal en la variable de entorno `FOOTBALL_DATA_TOKEN`. Los ficheros que generan ya
están en el repositorio, de modo que el resto del cuaderno puede ejecutarse sin ella.

## Flujo de trabajo

- Rama `main` reservada para código funcional e integrado.
- Cada tarea se desarrolla en su propia rama (`bloque1-partidos`, `bloque1-jugadores`...).
- La integración en `main` se realiza mediante Pull Request.
