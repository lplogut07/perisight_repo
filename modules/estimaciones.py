import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from modules.carga_datos import COLORES_CAT, COLOR_PRIMARIO, COLOR_DETERIORADO, COLOR_OK, COLOR_MEDIO


def mostrar_estimaciones(df: "pd.DataFrame", df_global: "pd.DataFrame") -> None:
    st.title("📈 Estimaciones y Proyecciones")
    st.markdown(
        "Herramientas de planificación basadas en el histórico del dataset. "
        "Ajusta los parámetros con los controles para generar proyecciones personalizadas."
    )

    # ── Estimación 1: Stock sugerido ──────────────────────────────────────────
    st.subheader("📦 Stock sugerido por categoría")
    st.markdown(
        "Estimación del lote de compra óptimo basada en la demanda diaria histórica "
        "y el nivel de stock de seguridad deseado."
    )

    col_param1, col_param2 = st.columns(2)
    with col_param1:
        dias_proyeccion = st.slider("Días del próximo período a planificar:", 7, 30, 14)
    with col_param2:
        factor_seguridad = st.slider("Factor de seguridad adicional (%):", 0, 30, 15)

    stock_medio = df.groupby('category').agg(
        demanda_media=('daily_demand', 'mean'),
        variabilidad=('demand_variability', 'mean')
    ).round(1)

    stock_medio['stock_base'] = (stock_medio['demanda_media'] * dias_proyeccion).round(0).astype(int)
    stock_medio['stock_seguridad'] = (stock_medio['stock_base'] * factor_seguridad / 100).round(0).astype(int)
    stock_medio['stock_sugerido'] = stock_medio['stock_base'] + stock_medio['stock_seguridad']

    col_tabla, col_graf = st.columns([1, 1])

    with col_tabla:
        st.dataframe(
            stock_medio.rename(columns={
                'demanda_media': 'Demanda diaria media',
                'variabilidad': 'Variabilidad demanda',
                'stock_base': 'Stock base (uds)',
                'stock_seguridad': 'Stock seguridad (uds)',
                'stock_sugerido': 'Stock sugerido (uds)',
            }),
            use_container_width=True
        )

    with col_graf:
        fig, ax = plt.subplots(figsize=(7, 5))
        colores_stock = COLORES_CAT[:len(stock_medio)]
        barras = ax.bar(stock_medio.index, stock_medio['stock_sugerido'], color=colores_stock)
        ax.bar_label(barras, padding=3, fontsize=8)
        ax.set_title(f'Stock sugerido para los próximos {dias_proyeccion} días\npor categoría', fontweight='bold')
        ax.set_ylabel('Unidades')
        ax.set_xticklabels(stock_medio.index, rotation=30, ha='right', fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    st.caption(
        f"Stock base = demanda media × {dias_proyeccion} días. "
        f"Stock de seguridad = {factor_seguridad}% adicional para cubrir variabilidad."
    )

    st.divider()

    # ── Estimación 2: Merma proyectada ────────────────────────────────────────
    st.subheader("🗑️ Merma proyectada")
    st.markdown(
        "Proyección del desperdicio esperado basada en la tasa de merma histórica "
        "y el stock sugerido calculado arriba."
    )

    merma_est = df.groupby('category').agg(
        waste_pct_medio=('waste_pct', 'mean'),
        cost_price_medio=('cost_price', 'mean')
    ).round(2)

    merma_est['stock_sugerido'] = stock_medio['stock_sugerido']
    merma_est['unidades_merma_estimada'] = (
        merma_est['stock_sugerido'] * merma_est['waste_pct_medio'] / 100
    ).round(0).astype(int)
    merma_est['coste_merma_estimado_eur'] = (
        merma_est['unidades_merma_estimada'] * merma_est['cost_price_medio']
    ).round(2)

    col_merma1, col_merma2 = st.columns([1, 1])

    with col_merma1:
        st.dataframe(
            merma_est[['waste_pct_medio', 'unidades_merma_estimada', 'coste_merma_estimado_eur']]
            .rename(columns={
                'waste_pct_medio': 'Tasa merma histórica (%)',
                'unidades_merma_estimada': 'Unidades merma estimadas',
                'coste_merma_estimado_eur': 'Coste merma estimado (€)',
            }),
            use_container_width=True
        )

    with col_merma2:
        fig, ax = plt.subplots(figsize=(7, 5))
        merma_sorted = merma_est.sort_values('coste_merma_estimado_eur', ascending=False)
        colores_merma = [COLOR_DETERIORADO if v > merma_est['coste_merma_estimado_eur'].mean() else COLOR_MEDIO
                         for v in merma_sorted['coste_merma_estimado_eur']]
        barras = ax.barh(merma_sorted.index, merma_sorted['coste_merma_estimado_eur'], color=colores_merma)
        ax.bar_label(barras, padding=3, labels=[f'{v:,.0f} €' for v in merma_sorted['coste_merma_estimado_eur']],
                     fontsize=8)
        ax.set_title(f'Coste de merma estimado\npor categoría ({dias_proyeccion} días)', fontweight='bold')
        ax.set_xlabel('Coste estimado (€)')
        ax.grid(axis='x', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    total_merma = merma_est['coste_merma_estimado_eur'].sum()
    st.warning(
        f"💸 Coste total de merma proyectado para los próximos **{dias_proyeccion} días**: "
        f"**{total_merma:,.0f} €**"
    )

    st.divider()

    # ── Estimación 3: Simulador de impacto del markdown ───────────────────────
    st.subheader("🏷️ Simulador: ¿Cuánto ahorra aplicar markdown antes de que caduque?")
    st.markdown(
        "Compara el impacto histórico del markdown en una categoría específica. "
        "Datos basados en el histórico real del dataset filtrado."
    )

    cats_disponibles = sorted(df['category'].unique().tolist())
    cat_sim = st.selectbox("Categoría a simular:", cats_disponibles)
    pct_descuento = st.slider("Descuento a simular (%):", 5, 75, 20)

    datos_cat = df[df['category'] == cat_sim]

    if len(datos_cat[datos_cat['markdown_applied'] == 0]) == 0 or \
       len(datos_cat[datos_cat['markdown_applied'] == 1]) == 0:
        st.warning("⚠️ No hay suficientes datos para esta categoría con los filtros actuales.")
    else:
        waste_sin = datos_cat[datos_cat['markdown_applied'] == 0]['waste_pct'].mean()
        waste_con = datos_cat[datos_cat['markdown_applied'] == 1]['waste_pct'].mean()
        margen_sin = datos_cat[datos_cat['markdown_applied'] == 0]['profit_margin_pct'].mean()
        margen_con = datos_cat[datos_cat['markdown_applied'] == 1]['profit_margin_pct'].mean()

        col1, col2 = st.columns(2)
        col1.metric("Merma sin markdown (histórico)", f"{waste_sin:.1f}%")
        col2.metric(
            "Merma con markdown (histórico)",
            f"{waste_con:.1f}%",
            delta=f"{waste_con - waste_sin:.1f}%",
            delta_color="inverse"
        )

        col3, col4 = st.columns(2)
        col3.metric("Margen sin markdown (histórico)", f"{margen_sin:.1f}%")
        col4.metric(
            "Margen con markdown (histórico)",
            f"{margen_con:.1f}%",
            delta=f"{margen_con - margen_sin:.1f}%"
        )

        # Gráfico comparativo
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        grupos = ['Sin Markdown', 'Con Markdown']

        barras_w = axes[0].bar(grupos, [waste_sin, waste_con],
                                color=[COLOR_OK, COLOR_DETERIORADO], alpha=0.85)
        axes[0].bar_label(barras_w, padding=3, labels=[f'{v:.1f}%' for v in [waste_sin, waste_con]])
        axes[0].set_title(f'Merma media en {cat_sim}', fontweight='bold')
        axes[0].set_ylabel('waste_pct (%)')
        axes[0].grid(axis='y', linestyle='dashdot', alpha=0.6)

        colores_mg = [COLOR_OK if margen_sin >= 0 else COLOR_DETERIORADO,
                      COLOR_OK if margen_con >= 0 else COLOR_DETERIORADO]
        barras_m = axes[1].bar(grupos, [margen_sin, margen_con],
                                color=colores_mg, alpha=0.85)
        axes[1].bar_label(barras_m, padding=3, labels=[f'{v:.1f}%' for v in [margen_sin, margen_con]])
        axes[1].axhline(0, color='black', linewidth=0.8)
        axes[1].set_title(f'Margen de beneficio en {cat_sim}', fontweight='bold')
        axes[1].set_ylabel('profit_margin_pct (%)')
        axes[1].grid(axis='y', linestyle='dashdot', alpha=0.6)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        st.info(
            f"💡 Aplicar markdown en **{cat_sim}** reduce la merma en promedio un "
            f"**{abs(waste_con - waste_sin):.1f}%**, pero comprime el margen en "
            f"**{abs(margen_con - margen_sin):.1f}%**. "
            f"Aplícalo solo cuando el riesgo de deterioro sea moderado o alto y el "
            f"coste de la merma estimada supere el coste del descuento del {pct_descuento}%."
        )

        # Umbral de decisión
        precio_base_medio = datos_cat['base_price'].mean() if 'base_price' in datos_cat.columns else None
        if precio_base_medio:
            ahorro_merma = (waste_sin - waste_con) / 100 * precio_base_medio
            coste_descuento = pct_descuento / 100 * precio_base_medio
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Precio base medio (€/ud)", f"{precio_base_medio:.2f} €")
            col_b.metric("Ahorro estimado por ud (merma)", f"{ahorro_merma:.2f} €")
            col_c.metric(f"Coste del descuento ({pct_descuento}%)", f"{coste_descuento:.2f} €")

            if ahorro_merma > coste_descuento:
                st.success(
                    f"✅ El ahorro en merma ({ahorro_merma:.2f} €/ud) supera el coste del descuento "
                    f"({coste_descuento:.2f} €/ud). **El markdown es financieramente rentable** para {cat_sim}."
                )
            else:
                st.warning(
                    f"⚠️ El coste del descuento ({coste_descuento:.2f} €/ud) supera el ahorro en merma "
                    f"({ahorro_merma:.2f} €/ud). Considera reducir el descuento o aplicarlo más tarde."
                )
