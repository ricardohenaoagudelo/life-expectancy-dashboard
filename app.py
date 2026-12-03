"""Dashboard EDA: Life Expectancy (WHO). Ejecutar: streamlit run app.py."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# 1. Configuración y constantes
st.set_page_config(page_title="Esperanza de vida | WHO", page_icon="🌍", layout="wide")
DATA_PATH = Path(__file__).resolve().parent / "Life Expectancy Data.csv"
GROUPS = ["Developed", "Developing"]
LABELS = {"Developed": "Desarrollados", "Developing": "En desarrollo"}
PALETTE = {"Developed": "#087E8B", "Developing": "#E08A38"}
REQUIRED = ["Status", "Life expectancy", "Schooling", "Year"]
sns.set_theme(style="whitegrid", context="notebook")


# 2. Lectura y limpieza. No se imputan valores faltantes.
@st.cache_data
def load_data(path, modified_time):
    # modified_time permite invalidar la caché si cambia el CSV.
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    missing = [col for col in REQUIRED if col not in df.columns]
    if missing:
        raise ValueError(f"Columnas requeridas ausentes: {', '.join(missing)}")
    for col in ["Life expectancy", "Schooling", "Year"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").replace([float("inf"), -float("inf")], float("nan"))
    df["Status"] = df["Status"].astype("string").str.strip().str.title()
    return df


def render_plot(fig):
    """Muestra la figura y libera memoria en cada actualización."""
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def format_number(value):
    return "No disponible" if pd.isna(value) else f"{value:.2f} años"


# 3. Encabezado y carga segura
st.title("🌍 Esperanza de vida en el mundo (WHO)")
st.markdown("**Análisis exploratorio de datos | 2000–2015**")
st.caption("Comparación por nivel de desarrollo, escolaridad y evolución temporal. Unidad de observación: registro del dataset, no necesariamente un país único.")
try:
    df = load_data(str(DATA_PATH), DATA_PATH.stat().st_mtime_ns)
except (OSError, ValueError, pd.errors.ParserError) as exc:
    st.error(f"No se pudo cargar el dataset: {exc}")
    st.info("Ubica Life Expectancy Data.csv en la misma carpeta que app.py y verifica las columnas requeridas.")
    st.stop()

# 4. Filtros globales
# 4. Filtros globales
st.sidebar.header("Filtros de exploración")

status = st.sidebar.selectbox(
    "Nivel de desarrollo",
    ["Ambos grupos", *GROUPS],
    format_func=lambda x: LABELS.get(x, x)
)

years = st.sidebar.slider(
    "Rango de años",
    min_value=2000,
    max_value=2015,
    value=(2000, 2015),
    step=1
)

selected_groups = GROUPS if status == "Ambos grupos" else [status]

filtered = df.loc[
    df["Status"].isin(selected_groups) &
    df["Year"].between(*years)
].copy()

# Filtro adicional por país
countries = sorted(filtered["Country"].dropna().unique())

selected_countries = st.sidebar.multiselect(
    "Seleccionar países",
    options=countries,
    default=[],
    placeholder="Todos los países"
)

if selected_countries:
    filtered = filtered.loc[
        filtered["Country"].isin(selected_countries)
    ].copy()

st.sidebar.caption(
    "Si no seleccionas ningún país, se muestran todos "
    "los países disponibles según los filtros activos."
)

# 5. Exploración de datos y métricas
st.header("1. Exploración de datos")
st.caption(f"Selección: {LABELS.get(status, status)} | {years[0]}–{years[1]}")
life = filtered["Life expectancy"].dropna()
a, b, c = st.columns(3)
a.metric("Cantidad de registros", f"{len(filtered):,}")
b.metric("Esperanza de vida promedio", format_number(life.mean()))
c.metric("Desviación estándar", format_number(life.std(ddof=1)))
st.caption(f"Registros con esperanza de vida válida: {len(life):,}. Faltantes: {len(filtered)-len(life):,}. Desviación estándar muestral (n−1).")
if filtered.empty:
    st.warning("No hay registros para los filtros seleccionados.")

else:
    search = st.text_input(
        "Buscar en la tabla (opcional)",
        placeholder="País, año, nivel de desarrollo…"
    )

    table = filtered.copy()

    if search.strip():
        search_columns = ["Country", "Year", "Status"]

        mask = table[search_columns].astype("string").apply(
            lambda col: col.str.contains(
                search.strip(),
                case=False,
                regex=False,
                na=False
            )
        ).any(axis=1)

        table = table.loc[mask]

    st.dataframe(
        table,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Country": "País",
            "Year": "Año",
            "Status": "Nivel de desarrollo",
            "Life expectancy": "Esperanza de vida",
            "Adult Mortality": "Mortalidad adulta",
            "infant deaths": "Muertes infantiles",
            "Alcohol": "Consumo de alcohol",
            "percentage expenditure": "Indicador de gasto en salud",
            "Hepatitis B": "Hepatitis B",
            "Measles": "Sarampión",
            "BMI": "Índice de masa corporal",
            "under-five deaths": "Muertes en menores de 5 años",
            "Polio": "Poliomielitis",
            "Total expenditure": "Gasto total en salud",
            "Diphtheria": "Difteria",
            "HIV/AIDS": "VIH/SIDA",
            "GDP": "PIB per cápita",
            "Population": "Población",
            "thinness  1-19 years": "Delgadez de 1 a 19 años",
            "thinness 5-9 years": "Delgadez de 5 a 9 años",
            "Income composition of resources": "Composición de ingresos",
            "Schooling": "Escolaridad"
        }
    )

    st.caption(
        f"Filas visibles: {len(table):,}. "
        "La búsqueda de texto solo afecta la tabla; "
        "los filtros laterales afectan todo el EDA dinámico."
    )

    csv = filtered.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="Descargar datos filtrados (CSV)",
        data=csv,
        file_name="esperanza_de_vida_filtrada.csv",
        mime="text/csv"
    )
   
# 6. Visualizaciones dinámicas. Cada gráfico utiliza sus propios casos válidos.
st.header("2. Visualizaciones")
if not filtered.empty:
    left, right = st.columns(2)
    with left:
        st.subheader("Distribución de esperanza de vida")
        if life.empty:
            st.info("No hay datos válidos de esperanza de vida.")
        else:
            fig, ax = plt.subplots(figsize=(7, 4.5))
            sns.histplot(life, bins=20, color="#087E8B", edgecolor="white", ax=ax)
            ax.set(xlabel="Esperanza de vida (años)", ylabel="Frecuencia")
            render_plot(fig)
    with right:
        st.subheader("Escolaridad y esperanza de vida")
        pairs = filtered.dropna(subset=["Schooling", "Life expectancy"])
        if pairs.empty:
            st.info("No hay pares válidos de escolaridad y esperanza de vida.")
        else:
            fig, ax = plt.subplots(figsize=(7, 4.5))
            sns.scatterplot(data=pairs, x="Schooling", y="Life expectancy", hue="Status", hue_order=selected_groups, palette=PALETTE, alpha=.55, ax=ax)
            ax.set(xlabel="Escolaridad (años)", ylabel="Esperanza de vida (años)")
            handles, labels = ax.get_legend_handles_labels()
            ax.legend(handles, [LABELS.get(x, x) for x in labels], title="Desarrollo")
            render_plot(fig)
            if len(pairs) >= 2 and pairs["Schooling"].nunique() > 1 and pairs["Life expectancy"].nunique() > 1:
                r = stats.pearsonr(pairs["Schooling"], pairs["Life expectancy"]).statistic
                st.caption(f"Correlación de Pearson de la selección: {r:.3f} (n={len(pairs):,}). No implica causalidad.")
            else:
                st.caption("Correlación no calculable: variabilidad o registros insuficientes.")
    left, right = st.columns(2)
    with left:
        st.subheader("Evolución temporal")
        temporal = filtered.dropna(subset=["Life expectancy"]).groupby(["Year", "Status"], as_index=False)["Life expectancy"].mean()
        if temporal.empty:
            st.info("No hay datos válidos para la evolución temporal.")
        else:
            fig, ax = plt.subplots(figsize=(7, 4.5))
            sns.lineplot(data=temporal, x="Year", y="Life expectancy", hue="Status", hue_order=selected_groups, palette=PALETTE, marker="o", errorbar=None, ax=ax)
            ax.set(xlabel="Año", ylabel="Esperanza de vida promedio (años)")
            ax.set_xticks(sorted(temporal["Year"].unique())[::2])
            handles, labels = ax.get_legend_handles_labels()
            ax.legend(handles, [LABELS.get(x, x) for x in labels], title="Desarrollo")
            render_plot(fig)
            st.caption("Promedios por año y grupo, sin ponderación poblacional.")
    with right:
        st.subheader("Dispersión y valores atípicos")
        if life.empty:
            st.info("No hay datos válidos para el boxplot.")
        else:
            fig, ax = plt.subplots(figsize=(7, 4.5))
            sns.boxplot(data=filtered, x="Status", y="Life expectancy", hue="Status", order=selected_groups, hue_order=selected_groups, palette=PALETTE, legend=False, whis=1.5, ax=ax)
            ax.set(xlabel="Nivel de desarrollo", ylabel="Esperanza de vida (años)")
            ax.set_xticks(range(len(selected_groups)), [LABELS[x] for x in selected_groups])
            ax.axhline(44.2, color="#B84A4A", linestyle="--", linewidth=1, label="Umbral original: 44,2")
            ax.legend(loc="best")
            render_plot(fig)
            st.caption(f"Registros inferiores a 44,2 años en la selección: {(life < 44.2).sum():,}. Los bigotes y atípicos del boxplot se recalculan por grupo con la regla 1,5 × RIC.")
else:
    st.info("Las visualizaciones aparecerán cuando la selección contenga registros.")

# 7. Validación estadística: resultados históricos, deliberadamente fijos.
st.divider()

st.header("3. Comparación entre países desarrollados y en desarrollo")

st.info(
    "Los resultados de esta sección corresponden al análisis "
    "completo realizado entre 2000 y 2015. "
    "No cambian al modificar los filtros de la barra lateral."
)
a, b, c, d = st.columns(4)
a.metric("Países desarrollados", "79,2 años")
b.metric("Países en desarrollo", "67,1 años")
c.metric("Estadístico t", "47,8684")
d.metric("p-value", "2e-323")
st.markdown("""
La diferencia entre los promedios originales es de aproximadamente **12,1 años**.
La prueba de Welch contrasta la igualdad de medias sin exigir varianzas iguales.
El p-value reportado es extremadamente pequeño (cercano al límite de precisión numérica),
lo que aporta evidencia contra la igualdad de medias bajo los supuestos de la prueba.

**Limitaciones:** los registros de un mismo país en distintos años pueden estar correlacionados,
por lo que el supuesto de independencia puede incumplirse. La comparación no controla
factores de confusión, valores faltantes ni diferencias poblacionales. No demuestra causalidad.
Los valores originales se reproducen tal como fueron suministrados, no como una nueva
verificación estadística del CSV. Para inferencias más robustas conviene utilizar modelos de panel
o errores estándar agrupados por país.
""")

# 8. Comunicación de hallazgos originales para público no técnico (>150 palabras).
# 8. Hallazgos y recomendaciones para audiencia no técnica

st.divider()

st.header("4. Hallazgos y recomendaciones")

st.info(
    "Los siguientes hallazgos corresponden al análisis "
    "general de los datos entre 2000 y 2015, "
    "independientemente de los filtros seleccionados."
)

st.markdown("""
### ¿Qué analicé?

Se analizaron 2.938 registros correspondientes a 193 países,
durante el periodo comprendido entre 2000 y 2015.

El objetivo fue identificar factores sociales, económicos
y sanitarios relacionados con la esperanza de vida,
así como comparar los resultados entre países desarrollados
y países en desarrollo.

### ¿Qué encontré?

Los países desarrollados presentaron una esperanza de vida
promedio de 79,2 años, mientras que los países en desarrollo
presentaron un promedio de 67,1 años.

Esto representa una diferencia aproximada de 12,1 años.

Los datos analizados muestran que los países con mayores
niveles de escolaridad tienden a presentar una mayor
esperanza de vida. Esta relación permite identificar
la educación como uno de los indicadores asociados
al bienestar de una población.

También se identificaron registros con una esperanza
de vida inferior a 44,2 años.

### ¿Qué significa?

**Correlación no implica causalidad.**

Aunque ambas variables presentan un comportamiento
relacionado, no podemos afirmar que aumentar los años
de escolaridad sea directamente responsable de
incrementar la esperanza de vida.

Otros factores, como el acceso a servicios de salud,
la alimentación y las condiciones económicas,
también podrían estar relacionados con estos resultados.

### ¿Qué recomendaría?

Se recomienda analizar los indicadores educativos junto
con los indicadores económicos y sanitarios, evitando
tomar decisiones basadas exclusivamente en una sola variable.

También sería conveniente estudiar con mayor profundidad
los países con menor esperanza de vida e investigar las
condiciones particulares que podrían estar relacionadas
con estos resultados.
""")
st.divider()

st.markdown("### Acerca del proyecto")

st.markdown("""
**Autor:** Ricardo Andrés Henao Agudelo

**Programa:** Ingeniería de Sistemas

**Universidad:** Universidad Nacional Abierta y a Distancia - UNAD

**Curso:** Programación para el análisis de datos

**Grupo:** 24

**Fecha:** Diciembre de 2026

**Fuente de datos:** [Life Expectancy (WHO) - Kaggle](https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who)
""")

st.caption(
    "Dashboard académico desarrollado con Python y Streamlit."
)
