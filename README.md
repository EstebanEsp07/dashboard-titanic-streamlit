# Dashboard de Exploración de Datos - Dataset Titanic

Este es un dashboard interactivo desarrollado en Python utilizando **Streamlit** y **Plotly Express** para explorar y visualizar las variables del famoso dataset del Titanic.

## 🚀 Características específicas
- **Carga de Datos:** Filtros dinámicos en la barra lateral por género, clase y puerto de embarque.
- **Análisis Univariado:** Histogramas interactivos con diagramas de caja para ver la distribución de edades y tarifas.
- **Análisis Bivariado:** Gráficos de dispersión con líneas de tendencia (LOWESS/OLS) para analizar relaciones entre variables continuas.
- **Matriz de Correlación:** Mapa de calor (Heatmap) interactivo calculado automáticamente sobre las variables numéricas.

## 🛠️ Tecnologías utilizadas
- **Python 3**
- **Streamlit** (Interfaz de usuario y interactividad)
- **Plotly Express** (Gráficos interactivos)
- **Pandas** (Manipulación y limpieza de datos)
- **Statsmodels** (Cálculo de tendencias estadísticas)

## 📦 Instalación y Uso Local

1. Clonar el repositorio:
   ```bash
   git clone [https://github.com/EstebanEsp07/dashboard-titanic-streamlit.git](https://github.com/EstebanEsp07/dashboard-titanic-streamlit.git)
   cd dashboard-titanic-streamlit
2. Crear el entorno virtual
    python -m venv .venv
    # En Windows:
    .venv\Scripts\activate
3. Instalar dependencias:
    pip install -r requirements.txt   
4. Correr app
    streamlit run app.py    