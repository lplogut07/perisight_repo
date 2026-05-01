import os
import matplotlib.pyplot as plt
import streamlit as st

from modules.carga_datos import cargar_desde_ruta, cargar_desde_bytes
from modules.dashboard import mostrar_dashboard
from modules.bloques import mostrar_bloques
from modules.interbloque import mostrar_interbloque
from modules.alertas import mostrar_alertas
from modules.estimaciones import mostrar_estimaciones

# ── Configuración de página ────────────────────────────────────────────────────
st.set_page_config(
    page_title="PeriSight",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Estilo global matplotlib ───────────────────────────────────────────────────
plt.rcParams.update({
    'font.family': 'sans-serif',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
})

# ── Ruta por defecto del dataset ───────────────────────────────────────────────
_RUTAS_POSIBLES = [
    'data/perishable_goods_management.csv',
    '../perishable_goods_management.csv',
    'perishable_goods_management.csv',
]
DEFAULT_PATH = next(
    (p for p in _RUTAS_POSIBLES if os.path.exists(p)),
    'data/perishable_goods_management.csv'
)

# ── Sidebar ────────────────────────────────────────────────────────────────────
st.sidebar.title("🛒 PeriSight")
st.sidebar.caption("Plataforma de Análisis de Inventario Perecedero")
st.sidebar.divider()

uploaded = st.sidebar.file_uploader("📂 Cargar tu propio dataset", type=['csv'])

# ── Carga de datos ─────────────────────────────────────────────────────────────
try:
    if uploaded is not None:
        df = cargar_desde_bytes(uploaded.getvalue())
    else:
        if not os.path.exists(DEFAULT_PATH):
            st.error(
                f"⚠️ No se encontró el dataset en `{DEFAULT_PATH}`.  \n"
                "Coloca el archivo `perishable_goods_management.csv` en la carpeta `data/`  \n"
                "o cárgalo manualmente desde el panel lateral."
            )
            st.stop()
        df = cargar_desde_ruta(DEFAULT_PATH)
except Exception as e:
    st.error(f"Error al cargar los datos: {e}")
    st.stop()

# ── Filtros ────────────────────────────────────────────────────────────────────
st.sidebar.divider()
st.sidebar.subheader("🔍 Filtros")

regiones = ["Todas"] + sorted(df['region'].unique().tolist())
region_sel = st.sidebar.selectbox("Región", regiones)

cat_sel = st.sidebar.multiselect(
    "Categoría de producto",
    sorted(df['category'].unique()),
    default=sorted(df['category'].unique())
)

# ── Aplicar filtros ────────────────────────────────────────────────────────────
df_filtrado = df.copy()
if region_sel != "Todas":
    df_filtrado = df_filtrado[df_filtrado['region'] == region_sel]
if cat_sel:
    df_filtrado = df_filtrado[df_filtrado['category'].isin(cat_sel)]

st.sidebar.divider()
st.sidebar.caption(f"📊 {len(df_filtrado):,} registros seleccionados")
st.sidebar.caption("📅 Dataset: 2023–2024")

# ── Guardia de DataFrame vacío ─────────────────────────────────────────────────
if len(df_filtrado) == 0:
    st.warning("⚠️ No hay datos para los filtros seleccionados. Amplía la selección.")
    st.stop()

# ── Navegación ─────────────────────────────────────────────────────────────────
st.sidebar.divider()
modulo = st.sidebar.radio(
    "Módulo",
    [
        "🏠 Dashboard Global",
        "📊 Análisis por Bloques",
        "🔗 Análisis Interbloque",
        "🚨 Alertas y Recomendaciones",
        "📈 Estimaciones",
    ],
    label_visibility="collapsed"
)

# ── Enrutamiento ───────────────────────────────────────────────────────────────
if modulo == "🏠 Dashboard Global":
    mostrar_dashboard(df_filtrado, df)
elif modulo == "📊 Análisis por Bloques":
    mostrar_bloques(df_filtrado, df)
elif modulo == "🔗 Análisis Interbloque":
    mostrar_interbloque(df_filtrado, df)
elif modulo == "🚨 Alertas y Recomendaciones":
    mostrar_alertas(df_filtrado, df)
elif modulo == "📈 Estimaciones":
    mostrar_estimaciones(df_filtrado, df)

# ── Footer ─────────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "PeriSight © 2025 — Junhao Yang · Dyliana Dimchovska · Luís Pablo López · Víctor López | "
    "UPV — Grado en Ciencia de Datos"
)
