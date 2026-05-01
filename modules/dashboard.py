import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from modules.carga_datos import COLORES_CAT, COLOR_DETERIORADO, COLOR_OK, COLOR_MEDIO, COLOR_PRIMARIO


def mostrar_dashboard(df: "pd.DataFrame", df_global: "pd.DataFrame") -> None:
    st.title("🏠 Dashboard Global")
    st.markdown("Vista ejecutiva del estado del inventario perecedero.")

    st.info(
        "💡 El análisis de 100.000 transacciones revela que la merma destruye directamente el margen "
        "de beneficio: los productos que se deterioran tienen un margen medio notablemente inferior al "
        "de los que se venden correctamente. Reducir la tasa de deterioro del 19,4% actual es la "
        "palanca de mejora con mayor impacto financiero."
    )

    # ── KPIs ──────────────────────────────────────────────────────────────────
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(
            "Margen de beneficio medio",
            f"{df['profit_margin_pct'].mean():.1f}%",
            help="Margen neto medio por transacción"
        )
    with col2:
        tasa_det = df['was_spoiled'].mean() * 100
        st.metric(
            "Tasa de deterioro",
            f"{tasa_det:.1f}%",
            delta="-2.1% vs objetivo",
            delta_color="normal"
        )
    with col3:
        st.metric("Coste de merma medio", f"{df['waste_cost'].mean():.2f} €")
    with col4:
        st.metric("Ingresos totales", f"{df['revenue'].sum() / 1e6:.1f} M€")
    with col5:
        st.metric(
            "Productos en alerta roja",
            f"{(df['nivel_alerta'] == '🔴 Alto').sum():,}"
        )

    st.divider()

    # ── Gráfico 1: Tasa de deterioro por categoría ────────────────────────────
    col_a, col_b = st.columns(2)

    with col_a:
        tasa_cat = (
            df.groupby('category')['was_spoiled']
            .mean()
            .mul(100)
            .sort_values(ascending=True)
        )
        media_global = df['was_spoiled'].mean() * 100

        fig, ax = plt.subplots(figsize=(7, 5))
        colores = [COLOR_DETERIORADO if v > media_global else COLOR_OK for v in tasa_cat.values]
        barras = ax.barh(tasa_cat.index, tasa_cat.values, color=colores)
        ax.bar_label(barras, padding=3, labels=[f'{v:.1f}%' for v in tasa_cat.values], fontsize=9)
        ax.axvline(media_global, color='black', linewidth=1.5, linestyle='--',
                   label=f'Media global ({media_global:.1f}%)')
        ax.set_title('Tasa de deterioro por categoría de producto', fontweight='bold')
        ax.set_xlabel('Tasa de deterioro (%)')
        ax.grid(axis='x', linestyle='dashdot', alpha=0.6)
        ax.legend(fontsize=8)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Categorías por encima de la media global aparecen en rojo.")

    # ── Gráfico 2: Margen de beneficio por categoría ──────────────────────────
    with col_b:
        margen_cat = (
            df.groupby('category')['profit_margin_pct']
            .mean()
            .sort_values(ascending=True)
        )

        fig, ax = plt.subplots(figsize=(7, 5))
        colores_mg = [COLOR_DETERIORADO if v < 0 else COLOR_OK for v in margen_cat.values]
        barras = ax.barh(margen_cat.index, margen_cat.values, color=colores_mg)
        ax.bar_label(barras, padding=3, labels=[f'{v:.1f}%' for v in margen_cat.values], fontsize=9)
        ax.axvline(0, color='black', linewidth=1, linestyle='-')
        ax.set_title('Margen de beneficio medio por categoría', fontweight='bold')
        ax.set_xlabel('Margen de beneficio (%)')
        ax.grid(axis='x', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Categorías con margen negativo en rojo. Ready_to_Eat es la única categoría con pérdidas medias.")

    st.divider()

    col_c, col_d = st.columns(2)

    # ── Gráfico 3: Coste de merma vs Beneficio neto por categoría ─────────────
    with col_c:
        s_waste = df.groupby('category')['waste_cost'].mean().round(0).astype(int)
        s_profit = df.groupby('category')['profit'].mean().round(0).astype(int)

        df_medias = (
            s_waste.to_frame('Coste merma')
            .join(s_profit.to_frame('Beneficio neto'))
            .sort_values('Coste merma', ascending=False)
        )

        fig, ax = plt.subplots(figsize=(7, 5))
        x = np.arange(len(df_medias.index))
        ancho = 0.38

        b1 = ax.bar(x - ancho / 2, df_medias['Coste merma'], width=ancho,
                    color=COLOR_DETERIORADO, label='Coste medio merma (€)')
        b2 = ax.bar(x + ancho / 2, df_medias['Beneficio neto'], width=ancho,
                    color=COLOR_OK, label='Beneficio neto medio (€)')
        ax.bar_label(b1, padding=2, fmt='%d', fontsize=7, rotation=45, color='#7B0000')
        ax.bar_label(b2, padding=2, fmt='%d', fontsize=7, rotation=45, color='#145A32')
        ax.axhline(0, color='black', linewidth=1)
        ax.set_xticks(x)
        ax.set_xticklabels(df_medias.index, rotation=30, ha='right', fontsize=8)
        ax.set_title('Coste de merma vs Beneficio neto por categoría', fontweight='bold')
        ax.set_ylabel('Valor medio por transacción (€)')
        ax.legend(fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Pharmaceuticals tiene el mayor coste de merma absoluto pero también el mayor beneficio por su alto precio unitario.")

    # ── Gráfico 4: Heatmap Margen Región × Categoría ──────────────────────────
    with col_d:
        tabla_calor = df.pivot_table(
            index='category',
            columns='region',
            values='profit_margin_pct',
            aggfunc='mean'
        )

        fig, ax = plt.subplots(figsize=(7, 5))
        im = ax.imshow(tabla_calor.values, cmap='RdYlGn', aspect='auto', vmin=-20, vmax=40)
        plt.colorbar(im, ax=ax, label='Margen (%)', shrink=0.8)

        ax.set_xticks(range(len(tabla_calor.columns)))
        ax.set_yticks(range(len(tabla_calor.index)))
        ax.set_xticklabels(tabla_calor.columns, fontsize=8, rotation=20, ha='right')
        ax.set_yticklabels(tabla_calor.index, fontsize=8)

        for i in range(len(tabla_calor.index)):
            for j in range(len(tabla_calor.columns)):
                val = tabla_calor.iloc[i, j]
                color = 'white' if abs(val) > 25 else 'black'
                ax.text(j, i, f'{val:.1f}%', ha='center', va='center', fontsize=7, color=color)

        ax.set_title('Margen de beneficio medio\nRegión × Categoría', fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Los márgenes son notablemente homogéneos entre regiones; la variación es principalmente por categoría.")
