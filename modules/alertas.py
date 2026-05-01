import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from modules.carga_datos import (
    COLORES_CAT, COLOR_DETERIORADO, COLOR_OK, COLOR_MEDIO, COLOR_PRIMARIO
)

_ORDEN_ALERTAS = ['🔴 Alto', '🟡 Moderado', '🟢 Bajo']
_COLORES_ALERTAS = [COLOR_DETERIORADO, COLOR_MEDIO, COLOR_OK]


def _recomendar_accion(row) -> str:
    if row['nivel_alerta'] == '🔴 Alto':
        return '⚡ Aplicar markdown inmediato. Revisar proveedor si es recurrente.'
    elif row['nivel_alerta'] == '🟡 Moderado':
        return '👀 Activar promoción o reubicación en punto de venta destacado.'
    return '✅ Continuar con el plan de ventas estándar.'


def mostrar_alertas(df: "pd.DataFrame", df_global: "pd.DataFrame") -> None:
    st.title("🚨 Alertas y Recomendaciones")
    st.markdown(
        "Sistema de semáforo de riesgo de deterioro. El score de riesgo combina "
        "`spoilage_risk`, `days_until_expiry` y la tasa de merma histórica de la categoría."
    )

    st.info(
        "💡 **Fórmula del score de riesgo:**  \n"
        "`risk_score = 0.5 × spoilage_risk + 0.3 × (1 / max(days_until_expiry, 1)) + 0.2 × (waste_pct_cat_mean / 100)`  \n"
        "Rango: 0–1 | 🟢 Bajo (< 0.33) | 🟡 Moderado (0.33–0.66) | 🔴 Alto (> 0.66)"
    )

    # ── KPIs de alerta ────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    col1.metric("🔴 Alerta alta", f"{(df['nivel_alerta'] == '🔴 Alto').sum():,}")
    col2.metric("🟡 Alerta moderada", f"{(df['nivel_alerta'] == '🟡 Moderado').sum():,}")
    col3.metric("🟢 Bajo riesgo", f"{(df['nivel_alerta'] == '🟢 Bajo').sum():,}")

    st.divider()

    col_graf, col_tabla = st.columns([1, 1])

    # ── Gráfico: distribución de alertas por categoría ────────────────────────
    with col_graf:
        st.subheader("Distribución de alertas por categoría")

        pivot = (df.groupby(['category', 'nivel_alerta'])
                   .size()
                   .unstack(fill_value=0))
        for nivel in _ORDEN_ALERTAS:
            if nivel not in pivot.columns:
                pivot[nivel] = 0
        pivot = pivot[_ORDEN_ALERTAS]
        pivot_pct = pivot.div(pivot.sum(axis=1), axis=0) * 100
        pivot_pct = pivot_pct.sort_values('🔴 Alto', ascending=False)

        fig, ax = plt.subplots(figsize=(7, 5))
        bottom = np.zeros(len(pivot_pct))
        for nivel, color in zip(_ORDEN_ALERTAS, _COLORES_ALERTAS):
            vals = pivot_pct[nivel].values
            ax.bar(pivot_pct.index, vals, bottom=bottom, color=color, label=nivel, alpha=0.9)
            bottom += vals

        ax.set_title('Distribución de niveles de alerta por categoría', fontweight='bold')
        ax.set_ylabel('Porcentaje (%)')
        ax.set_xticklabels(pivot_pct.index, rotation=30, ha='right', fontsize=8)
        ax.legend(fontsize=8, loc='upper right')
        ax.grid(axis='y', linestyle='dashdot', alpha=0.5)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Las categorías con mayor proporción de rojo requieren acción inmediata.")

    # ── Gráfico: score medio por categoría ────────────────────────────────────
    with col_tabla:
        st.subheader("Score de riesgo medio por categoría")
        score_cat = df.groupby('category')['risk_score'].mean().sort_values(ascending=True)

        fig, ax = plt.subplots(figsize=(6, 5))
        colores_score = [
            COLOR_DETERIORADO if v >= 0.66 else COLOR_MEDIO if v >= 0.33 else COLOR_OK
            for v in score_cat.values
        ]
        barras = ax.barh(score_cat.index, score_cat.values, color=colores_score)
        ax.bar_label(barras, padding=3, labels=[f'{v:.3f}' for v in score_cat.values], fontsize=8)
        ax.axvline(0.33, color=COLOR_MEDIO, linewidth=1.2, linestyle='--', alpha=0.7, label='Umbral Moderado')
        ax.axvline(0.66, color=COLOR_DETERIORADO, linewidth=1.2, linestyle='--', alpha=0.7, label='Umbral Alto')
        ax.set_title('Score de riesgo medio por categoría', fontweight='bold')
        ax.set_xlabel('risk_score (0–1)')
        ax.legend(fontsize=8)
        ax.set_xlim(0, 1)
        ax.grid(axis='x', linestyle='dashdot', alpha=0.5)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    st.divider()

    # ── Tabla de alertas filtrable ─────────────────────────────────────────────
    st.subheader("📋 Tabla de alertas y recomendaciones")

    nivel_filtro = st.selectbox(
        "Filtrar por nivel de alerta:",
        ["Todos", "🔴 Alto", "🟡 Moderado", "🟢 Bajo"]
    )

    # Añadir recomendación (sobre copia para no modificar el df en caché)
    df_alertas = df.copy()
    df_alertas['recomendacion'] = df_alertas.apply(_recomendar_accion, axis=1)

    cols_tabla = [c for c in [
        'product_name', 'category', 'region', 'spoilage_risk',
        'days_until_expiry', 'waste_pct', 'risk_score',
        'nivel_alerta', 'recomendacion'
    ] if c in df_alertas.columns]

    df_tabla = df_alertas[cols_tabla].sort_values('risk_score', ascending=False)

    if nivel_filtro != "Todos":
        df_tabla = df_tabla[df_tabla['nivel_alerta'] == nivel_filtro]

    column_config = {
        'risk_score': st.column_config.ProgressColumn(
            "Riesgo", format="%.3f", min_value=0, max_value=1
        ),
        'nivel_alerta': st.column_config.TextColumn("Alerta"),
        'recomendacion': st.column_config.TextColumn("Acción recomendada", width="large"),
        'spoilage_risk': st.column_config.NumberColumn("Riesgo deterioro", format="%.3f"),
        'waste_pct': st.column_config.NumberColumn("Merma (%)", format="%.1f"),
        'days_until_expiry': st.column_config.NumberColumn("Días hasta caducidad"),
        'product_name': st.column_config.TextColumn("Producto"),
        'category': st.column_config.TextColumn("Categoría"),
        'region': st.column_config.TextColumn("Región"),
    }

    st.dataframe(
        df_tabla.head(200),
        use_container_width=True,
        column_config=column_config,
        hide_index=True
    )

    st.caption(f"Mostrando hasta 200 de {len(df_tabla):,} registros con nivel: {nivel_filtro}")

    st.divider()

    # ── Análisis por proveedor ─────────────────────────────────────────────────
    st.subheader("🏭 Análisis por proveedor")
    st.markdown("Proveedores con mayor concentración de alertas rojas y deterioro. Candidatos a revisión de contrato.")

    df_proveedores = (
        df.assign(recomendacion=df.apply(_recomendar_accion, axis=1))
          .groupby('supplier_id')
          .agg(
              alertas_rojas=('nivel_alerta', lambda x: (x == '🔴 Alto').sum()),
              tasa_deterioro=('was_spoiled', lambda x: x.mean() * 100),
              score_riesgo_medio=('risk_score', 'mean'),
              n_transacciones=('was_spoiled', 'count'),
          )
          .round(3)
          .sort_values('alertas_rojas', ascending=False)
          .head(20)
    )
    df_proveedores.columns = [
        'Alertas 🔴 Alto', 'Tasa deterioro (%)', 'Score riesgo medio', 'N transacciones'
    ]

    st.dataframe(
        df_proveedores,
        use_container_width=True,
        column_config={
            'Score riesgo medio': st.column_config.ProgressColumn(
                "Score riesgo medio", format="%.3f", min_value=0, max_value=1
            )
        }
    )
    st.caption("Top 20 proveedores ordenados por número de alertas rojas.")
