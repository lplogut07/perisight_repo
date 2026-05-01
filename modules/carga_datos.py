import io
import math
import numpy as np
import pandas as pd
import streamlit as st

# ── Paleta de colores ──────────────────────────────────────────────────────────
COLOR_DETERIORADO = '#E74C3C'
COLOR_OK          = '#2ECC71'
COLOR_MEDIO       = '#F39C12'
COLOR_PRIMARIO    = '#3498DB'
COLOR_SECUNDARIO  = '#9B59B6'
COLOR_NEUTRO      = '#BDC3C7'

COLORES_CAT = [
    '#E74C3C', '#F39C12', '#F1C40F', '#2ECC71', '#1ABC9C',
    '#3498DB', '#9B59B6', '#E67E22', '#BDC3C7', '#34495E'
]

COLORES_GRADE = {'A': '#2ECC71', 'B': '#F39C12', 'C': '#E74C3C'}


def _preparar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica todo el Feature Engineering sobre el DataFrame crudo."""

    # ── Mapeo del mes ──────────────────────────────────────────────────────────
    dic_meses = {
        1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
        5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
        9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
    }
    df['month_name'] = df['month'].map(dic_meses)

    # ── Categorización del proveedor ───────────────────────────────────────────
    def cat_supplier(v):
        if v >= 9:   return 'Excelente'
        elif v == 8: return 'Bueno'
        else:        return 'Regular'

    df['supplier_score_cat'] = df['supplier_score'].apply(cat_supplier)

    # ── Categorización distribución ────────────────────────────────────────────
    def cat_distribution(v):
        if v < 24:    return 'Rápida'
        elif v <= 48: return 'Normal'
        else:         return 'Prolongada'

    df['distribution_hours_cat'] = df['distribution_hours'].apply(cat_distribution)

    # ── Categorización handling ────────────────────────────────────────────────
    def cat_handling(v):
        if v == 10:  return 'Óptima'
        elif v >= 8: return 'Cuidadosa'
        elif v >= 6: return 'Aceptable'
        return 'Deficiente'

    df['handling_score_cat'] = df['handling_score'].apply(cat_handling)

    # ── Categorización packaging ───────────────────────────────────────────────
    def cat_packaging(v):
        if v == 10:  return 'Excelente'
        elif v >= 8: return 'Bueno'
        elif v >= 6: return 'Deteriorado'
        return 'Insuficiente'

    df['packaging_score_cat'] = df['packaging_score'].apply(cat_packaging)

    # ── Variabilidad de demanda ────────────────────────────────────────────────
    def cat_demand_var(v):
        if v < 0.20:   return 'Baja'
        elif v < 0.40: return 'Mediana'
        return 'Alta'

    df['demand_variability_cat'] = df['demand_variability'].apply(cat_demand_var)

    # ── Transformación logarítmica daily_demand ────────────────────────────────
    df['daily_demand_log1p'] = df['daily_demand'].apply(math.log1p)

    # ── Codificación ordinal quality_grade ────────────────────────────────────
    df['quality_grade_num'] = df['quality_grade'].map({'C': 0, 'B': 1, 'A': 2})

    # ── Etiquetas legibles variables binarias ──────────────────────────────────
    df['was_spoiled_label'] = df['was_spoiled'].map({0: 'No deteriorado', 1: 'Deteriorado'})
    df['markdown_label']    = df['markdown_applied'].map({0: 'Sin Markdown', 1: 'Con Markdown'})
    df['is_promoted_label'] = df['is_promoted'].map({0: 'Sin Promoción', 1: 'Con Promoción'})

    # ── Merma media por categoría (para alertas) ───────────────────────────────
    waste_by_cat = df.groupby('category')['waste_pct'].mean()
    df['waste_pct_cat_mean'] = df['category'].map(waste_by_cat)

    # ── Score de riesgo compuesto ──────────────────────────────────────────────
    df['risk_score'] = (
        0.5 * df['spoilage_risk'] +
        0.3 * (1 / df['days_until_expiry'].clip(lower=1)) +
        0.2 * (df['waste_pct_cat_mean'] / 100)
    ).clip(0, 1)

    # ── Nivel de alerta ────────────────────────────────────────────────────────
    def nivel_alerta(r):
        if r < 0.33:   return '🟢 Bajo'
        elif r < 0.66: return '🟡 Moderado'
        return '🔴 Alto'

    df['nivel_alerta'] = df['risk_score'].apply(nivel_alerta)

    return df


@st.cache_data
def cargar_desde_ruta(ruta: str) -> pd.DataFrame:
    df = pd.read_csv(ruta)
    return _preparar_datos(df)


@st.cache_data
def cargar_desde_bytes(datos: bytes) -> pd.DataFrame:
    df = pd.read_csv(io.BytesIO(datos))
    return _preparar_datos(df)
