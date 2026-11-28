import os
import glob
import warnings

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")

st.set_page_config(
    page_title="Global Power Plant Database | Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------------------
# Carga de datos: KaggleHub (dataset público) o archivo CSV suministrado
# ---------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_from_kaggle():
    import kagglehub
    folder = kagglehub.dataset_download("eshaan90/global-power-plant-database")
    csv_files = glob.glob(os.path.join(folder, "**", "*.csv"), recursive=True)
    if not csv_files:
        raise FileNotFoundError("Kaggle no devolvió archivos CSV.")
    preferred = [p for p in csv_files if "power" in os.path.basename(p).lower()]
    path = preferred[0] if preferred else csv_files[0]
    return pd.read_csv(path, low_memory=False)

@st.cache_data(show_spinner=False)
def load_uploaded_file(file_bytes):
    from io import BytesIO
    return pd.read_csv(BytesIO(file_bytes), low_memory=False)

def resolve_column(df, candidates, required=True):
    for col in candidates:
        if col in df.columns:
            return col
    if required:
        raise ValueError(f"No se encontró ninguna de estas columnas: {candidates}")
    return None

st.title("⚡ Panorama mundial de las centrales eléctricas")
st.subheader("Capacidad instalada, tecnologías de generación y evolución de la infraestructura energética")
st.caption("Global Power Plant Database · Análisis exploratorio de datos de la Tarea 3 · UNAD")

with st.sidebar:
    st.header("Configuración y filtros")
    st.markdown("**Fuente de datos**")
    uploaded = st.file_uploader("Si la descarga automática falla, carga el CSV de Kaggle", type=["csv"])
    st.caption("Dataset público: eshaan90 / global-power-plant-database")

try:
    with st.spinner("Cargando el conjunto de datos..."):
        if uploaded is not None:
            df = load_uploaded_file(uploaded.getvalue())
            origen = "Archivo CSV cargado por el usuario"
        else:
            df = load_from_kaggle()
            origen = "KaggleHub: eshaan90/global-power-plant-database"
except Exception as exc:
    st.error("No fue posible cargar automáticamente el dataset.")
    st.markdown(
        "Descarga el archivo CSV desde [Kaggle](https://www.kaggle.com/datasets/eshaan90/global-power-plant-database) "
        "y cárgalo en el panel izquierdo. Si Kaggle solicita autenticación, utiliza la descarga manual."
    )
    st.code(str(exc))
    st.stop()

# Compatibilidad con nombres de columnas de distintas versiones del dataset
try:
    col_fuel = resolve_column(df, ["fuel1", "primary_fuel", "fuel"])
    col_capacity = resolve_column(df, ["capacity_mw", "capacity"])
    col_country = resolve_column(df, ["country_long", "country"], required=False)
    col_year = resolve_column(df, ["commissioning_year", "year"], required=False)
    col_generation = resolve_column(df, ["generation_gwh_2016"], required=False)
    col_name = resolve_column(df, ["name", "plant_name"], required=False)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

# Normalización de tipos para análisis y filtros
df[col_capacity] = pd.to_numeric(df[col_capacity], errors="coerce")
if col_year:
    df[col_year] = pd.to_numeric(df[col_year], errors="coerce")
if col_generation:
    df[col_generation] = pd.to_numeric(df[col_generation], errors="coerce")
df[col_fuel] = df[col_fuel].fillna("Sin información").astype(str)
if col_country:
    df[col_country] = df[col_country].fillna("Sin información").astype(str)

df = df.dropna(subset=[col_capacity]).copy()
if df.empty:
    st.error("El dataset no contiene registros con capacidad instalada válida.")
    st.stop()

# Filtros interactivos
with st.sidebar:
    fuels = sorted(df[col_fuel].dropna().unique().tolist())
    selected_fuels = st.multiselect(
        "Combustible primario",
        options=fuels,
        default=fuels,
        help="Selecciona una o varias tecnologías de generación."
    )
    min_cap = float(df[col_capacity].min())
    max_cap = float(df[col_capacity].max())
    if min_cap == max_cap:
        cap_range = (min_cap, max_cap)
        st.caption(f"Capacidad disponible: {min_cap:,.2f} MW")
    else:
        cap_range = st.slider(
            "Capacidad instalada (MW)",
            min_value=min_cap,
            max_value=max_cap,
            value=(min_cap, max_cap),
            help="Limita el análisis al intervalo de capacidad seleccionado."
        )
    if col_country:
        countries = sorted(df[col_country].dropna().unique().tolist())
        selected_countries = st.multiselect(
            "País (opcional)",
            options=countries,
            default=[],
            help="Si no seleccionas países, se incluyen todos."
        )
    else:
        selected_countries = []

filtered = df[
    df[col_fuel].isin(selected_fuels)
    & df[col_capacity].between(cap_range[0], cap_range[1])
].copy()
if col_country and selected_countries:
    filtered = filtered[filtered[col_country].isin(selected_countries)]

st.caption(f"Fuente cargada: {origen} · Registros originales: {len(df):,} · Registros después de filtros: {len(filtered):,}")

if filtered.empty:
    st.warning("No hay registros para los filtros seleccionados. Amplía el intervalo o selecciona otros combustibles.")
    st.stop()

# Indicadores principales
st.markdown("### Indicadores de exploración")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Centrales seleccionadas", f"{len(filtered):,}")
m2.metric("Capacidad media", f"{filtered[col_capacity].mean():,.2f} MW")
m3.metric("Desviación estándar", f"{filtered[col_capacity].std():,.2f} MW" if len(filtered) > 1 else "No disponible")
m4.metric("Capacidad mediana", f"{filtered[col_capacity].median():,.2f} MW")

st.info(
    "La capacidad media puede verse elevada por unas pocas centrales de gran tamaño. "
    "Por eso se presenta también la mediana, que representa mejor el valor central cuando hay diferencias muy grandes entre plantas."
)

# Exploración tabular
with st.expander("Exploración de datos: consultar registros filtrados", expanded=False):
    useful_cols = [c for c in [col_name, col_country, col_fuel, col_capacity, col_year, col_generation] if c and c in filtered.columns]
    st.dataframe(
        filtered[useful_cols].sort_values(col_capacity, ascending=False),
        use_container_width=True,
        hide_index=True
    )
    st.download_button(
        "Descargar datos filtrados (CSV)",
        data=filtered[useful_cols].to_csv(index=False).encode("utf-8"),
        file_name="centrales_filtradas.csv",
        mime="text/csv"
    )

# Visualizaciones adaptadas al EDA de Tarea 3
st.markdown("### Visualizaciones")
tab1, tab2, tab3 = st.tabs([
    "Tecnologías y capacidad",
    "Capacidad y generación",
    "Evolución de la infraestructura"
])

with tab1:
    left, right = st.columns(2)
    with left:
        fuel_count = filtered[col_fuel].value_counts().head(12).sort_values()
        fig, ax = plt.subplots(figsize=(8, 5))
        fuel_count.plot(kind="barh", ax=ax, color="#2878B5")
        ax.set_title("Cantidad de centrales por tecnología")
        ax.set_xlabel("Número de centrales")
        ax.set_ylabel("Combustible primario")
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
    with right:
        cap_by_fuel = filtered.groupby(col_fuel)[col_capacity].sum().sort_values(ascending=False).head(12).sort_values()
        fig, ax = plt.subplots(figsize=(8, 5))
        cap_by_fuel.plot(kind="barh", ax=ax, color="#E07A32")
        ax.set_title("Capacidad instalada acumulada por tecnología")
        ax.set_xlabel("Capacidad instalada (MW)")
        ax.set_ylabel("Combustible primario")
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
    st.caption("La cantidad de centrales y la capacidad total responden preguntas diferentes: una tecnología puede tener muchas plantas pequeñas o pocas plantas de gran tamaño.")

with tab2:
    if col_generation:
        scatter = filtered.dropna(subset=[col_generation]).copy()
        scatter = scatter[(scatter[col_generation] >= 0) & (scatter[col_capacity] > 0)]
        if len(scatter) > 0:
            # Muestra acotada para mantener fluida la visualización en el navegador
            if len(scatter) > 5000:
                scatter = scatter.sample(5000, random_state=42)
            fig, ax = plt.subplots(figsize=(10, 5.5))
            sns.scatterplot(
                data=scatter, x=col_capacity, y=col_generation,
                hue=col_fuel, alpha=0.55, s=35, linewidth=0,
                legend=False, ax=ax
            )
            ax.set_xscale("log")
            ax.set_yscale("symlog")
            ax.set_title("Relación entre capacidad instalada y generación reportada en 2016")
            ax.set_xlabel("Capacidad instalada (MW, escala logarítmica)")
            ax.set_ylabel("Generación eléctrica 2016 (GWh, escala simétrica)")
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
            st.caption("La nube de puntos permite observar si las centrales con mayor capacidad también tienden a reportar mayor generación. La asociación no demuestra que una variable cause la otra.")
        else:
            st.warning("No hay datos de generación 2016 válidos para la selección actual.")
    else:
        st.warning("La versión del CSV no contiene generation_gwh_2016; esta visualización no está disponible.")

with tab3:
    if col_year:
        trend = filtered.dropna(subset=[col_year]).copy()
        trend = trend[trend[col_year].between(1950, 2020)]
        if len(trend):
            top_fuels = filtered.groupby(col_fuel)[col_capacity].sum().nlargest(5).index
            trend = trend[trend[col_fuel].isin(top_fuels)]
            yearly = trend.groupby([col_year, col_fuel])[col_capacity].sum().reset_index()
            fig, ax = plt.subplots(figsize=(10, 5.5))
            sns.lineplot(data=yearly, x=col_year, y=col_capacity, hue=col_fuel, linewidth=2, ax=ax)
            ax.set_title("Capacidad incorporada por año de puesta en operación (1950–2020)")
            ax.set_xlabel("Año de puesta en operación")
            ax.set_ylabel("Capacidad añadida (MW)")
            ax.legend(title="Combustible primario", bbox_to_anchor=(1.02, 1), loc="upper left")
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
            st.caption("La figura considera las cinco tecnologías con mayor capacidad acumulada dentro de los filtros activos y solo las centrales con año informado.")
        else:
            st.warning("No hay años de puesta en operación disponibles dentro del periodo 1950–2020 para los filtros actuales.")
    else:
        st.warning("La versión del CSV no contiene commissioning_year; esta visualización no está disponible.")

# Validación estadística: resultados reales de Tarea 3, no recalculados sobre filtros
st.markdown("### Validación estadística del análisis original")
st.markdown("**Prueba t de Welch: capacidad instalada de plantas solares frente a eólicas**")
v1, v2, v3, v4 = st.columns(4)
v1.metric("Media Solar", "10.63 MW")
v2.metric("Media Wind", "45.79 MW")
v3.metric("Estadístico t", "-23.55")
v4.metric("Valor p", "3.72 × 10⁻¹¹⁷")
st.write(
    "En el análisis completo de la Tarea 3 se compararon 5,424 plantas solares y 5,084 eólicas. "
    "La diferencia observada es estadísticamente significativa (p menor que 0.05), por lo que se descarta "
    "la hipótesis de que ambos grupos tengan la misma capacidad media. En términos sencillos, las plantas "
    "eólicas del conjunto analizado suelen tener una capacidad instalada mayor que las solares. "
    "Este resultado describe una diferencia entre los grupos; no significa que el tipo de combustible "
    "por sí solo cause esa diferencia."
)
st.caption("Resultado transcrito del notebook de Tarea 3. Se mantiene fijo para conservar la prueba original y no presentarla como un nuevo análisis filtrado.")

# Hallazgos y narrativa (audiencia no técnica; basada en el notebook de Tarea 3)
st.markdown("### Hallazgos: ¿qué significan los datos para la toma de decisiones?")
st.markdown("""
**¿Qué analicé?**  
Se estudió una base mundial de centrales eléctricas. Cada registro representa una planta e incluye información sobre su tecnología de generación, capacidad instalada, país y, cuando está disponible, año de entrada en operación y generación eléctrica. El objetivo fue comprender cómo se distribuye la infraestructura de generación y qué diferencias existen entre tecnologías.

**¿Qué encontré?**  
La base reúne 28.664 centrales y 22 variables. La capacidad típica es mucho menor que el promedio: la mediana es de 18,64 MW, mientras que la media alcanza 186,10 MW. Esto ocurre porque conviven numerosas plantas pequeñas con un grupo reducido de megaproyectos. También se encontró que el carbón representa aproximadamente el 7,6 % de las centrales, pero concentra cerca del 34,9 % de la capacidad total. En cambio, la energía solar representa alrededor del 18,9 % de las plantas y cerca del 1,1 % de la capacidad. La capacidad instalada también tiende a aumentar junto con la generación reportada, aunque esa relación no demuestra causalidad.

**¿Qué significa?**  
Contar centrales no es suficiente para saber qué tecnología aporta más capacidad al sistema eléctrico. La escala de cada proyecto cambia considerablemente la lectura del panorama energético. Además, las plantas eólicas del conjunto tienen una capacidad media superior a las solares (45,79 frente a 10,63 MW), diferencia respaldada por la prueba estadística de la Tarea 3. Los datos disponibles tienen limitaciones: el año de puesta en operación falta en el 47,84 % de los registros y la generación de 2016 solo está disponible para una parte de las centrales. Por eso, las tendencias y comparaciones deben interpretarse con cautela.

**¿Qué se recomendaría?**  
Para planear inversiones o comparar tecnologías, conviene revisar simultáneamente el número de plantas y la capacidad acumulada, y no basarse únicamente en promedios. También se recomienda mejorar la cobertura de los años de puesta en operación y de los datos de generación, validar registros extremos y complementar esta base con información nacional más reciente antes de tomar decisiones de inversión o política energética.
""")

# Calidad de datos y alcance
with st.expander("Calidad de los datos y limitaciones"):
    st.markdown("""
    - El notebook de Tarea 3 reporta 28.664 registros y 22 variables, sin filas duplicadas.
    - El 47,84 % de las centrales no tiene año de puesta en operación registrado.
    - La generación de 2016 está disponible solo para una fracción de las plantas.
    - La capacidad instalada presenta una distribución muy asimétrica; se recomienda observar mediana y escala logarítmica además de la media.
    - La base tiene cobertura desigual entre países y fuentes. Los resultados describen los registros disponibles, no necesariamente toda la infraestructura mundial actual.
    """)

st.divider()
st.caption("Elaborado por Tatiana López Ávila · Grupo 2 · UNAD · Curso 203008069 · Tarea 4")
