import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── Configuración de la página ──────────────────────────────────────────────
st.set_page_config(
    page_title="Explorador de datos",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Explorador de datos")
st.caption("Carga un CSV y explora tu dataset de forma interactiva.")

# ── Carga de datos ───────────────────────────────────────────────────────────
uploaded_file = st.sidebar.file_uploader("Sube tu archivo CSV", type=["train.csv"])

@st.cache_data
def load_data(file):
    return pd.read_csv(file)

if uploaded_file is not None:
    df = load_data(uploaded_file)
else:
    st.sidebar.info("Usando el dataset de Titanic como ejemplo.")
    url = "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
    df = load_data(url)

# ── Sidebar: filtros globales ────────────────────────────────────────────────
st.sidebar.header("Filtros")

numeric_cols = df.select_dtypes(include="number").columns.tolist()
categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

# Filtro por columna categórica
if categorical_cols:
    filter_col = st.sidebar.selectbox("Filtrar por columna", ["(ninguno)"] + categorical_cols)
    if filter_col != "(ninguno)":
        opciones = df[filter_col].dropna().unique().tolist()
        seleccion = st.sidebar.multiselect(f"Valores de {filter_col}", opciones, default=opciones)
        df = df[df[filter_col].isin(seleccion)]

st.sidebar.markdown(f"**Filas cargadas:** {len(df):,}")

# ── Pestaña principal ────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["Vista general", "Distribuciones", "Correlaciones", "Comparaciones"])

# ── Tab 1: Vista general ─────────────────────────────────────────────────────
with tab1:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Filas", f"{df.shape[0]:,}")
    col2.metric("Columnas", df.shape[1])
    col3.metric("Valores nulos", int(df.isnull().sum().sum()))
    col4.metric("Columnas numéricas", len(numeric_cols))

    st.subheader("Primeras filas")
    st.dataframe(df.head(20), use_container_width=True)

    st.subheader("Estadísticas descriptivas")
    st.dataframe(df.describe().round(2), use_container_width=True)

    st.subheader("Valores nulos por columna")
    nulls = df.isnull().sum().reset_index()
    nulls.columns = ["Columna", "Nulos"]
    nulls = nulls[nulls["Nulos"] > 0].sort_values("Nulos", ascending=False)
    if nulls.empty:
        st.success("No hay valores nulos en el dataset.")
    else:
        fig_nulls = px.bar(
            nulls, x="Columna", y="Nulos",
            color="Nulos", color_continuous_scale="Reds",
            title="Valores nulos por columna",
        )
        fig_nulls.update_layout(showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig_nulls, use_container_width=True)

# ── Tab 2: Distribuciones ────────────────────────────────────────────────────
with tab2:
    st.subheader("Distribución de variables")

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("**Variable numérica**")
        if numeric_cols:
            num_col = st.selectbox("Selecciona columna", numeric_cols, key="dist_num")
            bins = st.slider("Número de bins", 5, 100, 30)
            fig_hist = px.histogram(
                df, x=num_col, nbins=bins,
                marginal="box",
                color_discrete_sequence=["#6366f1"],
                title=f"Distribución de {num_col}",
            )
            fig_hist.update_layout(bargap=0.05)
            st.plotly_chart(fig_hist, use_container_width=True)

    with col_right:
        st.markdown("**Variable categórica**")
        if categorical_cols:
            cat_col = st.selectbox("Selecciona columna", categorical_cols, key="dist_cat")
            top_n = st.slider("Mostrar top N categorías", 3, 30, 10)
            conteo = df[cat_col].value_counts().head(top_n).reset_index()
            conteo.columns = [cat_col, "Conteo"]
            fig_bar = px.bar(
                conteo, x=cat_col, y="Conteo",
                color="Conteo", color_continuous_scale="Blues",
                title=f"Top {top_n} valores de {cat_col}",
            )
            fig_bar.update_layout(coloraxis_showscale=False)
            st.plotly_chart(fig_bar, use_container_width=True)

# ── Tab 3: Correlaciones ─────────────────────────────────────────────────────
with tab3:
    st.subheader("Mapa de correlaciones")

    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr().round(2)
        fig_corr = px.imshow(
            corr,
            color_continuous_scale="RdBu_r",
            zmin=-1, zmax=1,
            text_auto=True,
            title="Matriz de correlación (Pearson)",
        )
        fig_corr.update_layout(height=500)
        st.plotly_chart(fig_corr, use_container_width=True)

        st.subheader("Dispersión entre dos variables")
        col_x = st.selectbox("Eje X", numeric_cols, index=0, key="scatter_x")
        col_y = st.selectbox("Eje Y", numeric_cols, index=min(1, len(numeric_cols)-1), key="scatter_y")
        color_by = st.selectbox("Color por", ["(ninguno)"] + categorical_cols, key="scatter_color")

        fig_scatter = px.scatter(
            df,
            x=col_x,
            y=col_y,
            color=None if color_by == "(ninguno)" else color_by,
            trendline="ols",
            opacity=0.7,
            title=f"{col_x} vs {col_y}",
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    else:
        st.warning("Se necesitan al menos 2 columnas numéricas para calcular correlaciones.")

# ── Tab 4: Comparaciones ─────────────────────────────────────────────────────
with tab4:
    st.subheader("Comparar variable numérica por grupo")

    if numeric_cols and categorical_cols:
        col_num = st.selectbox("Variable numérica", numeric_cols, key="comp_num")
        col_cat = st.selectbox("Agrupar por", categorical_cols, key="comp_cat")
        tipo = st.radio("Tipo de gráfico", ["Box plot", "Violin", "Barras (promedio)"], horizontal=True)

        if tipo == "Box plot":
            fig = px.box(df, x=col_cat, y=col_num, color=col_cat,
                         title=f"{col_num} por {col_cat}")
        elif tipo == "Violin":
            fig = px.violin(df, x=col_cat, y=col_num, color=col_cat,
                            box=True, title=f"{col_num} por {col_cat}")
        else:
            agg = df.groupby(col_cat)[col_num].mean().reset_index()
            agg.columns = [col_cat, f"Promedio de {col_num}"]
            fig = px.bar(agg, x=col_cat, y=f"Promedio de {col_num}",
                         color=col_cat, title=f"Promedio de {col_num} por {col_cat}")

        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Se necesita al menos una columna numérica y una categórica.")