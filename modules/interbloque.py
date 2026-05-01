import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from scipy import stats

from modules.carga_datos import (
    COLORES_CAT, COLORES_GRADE,
    COLOR_DETERIORADO, COLOR_OK, COLOR_MEDIO, COLOR_PRIMARIO, COLOR_SECUNDARIO
)

_COLS_CORR = [
    'spoilage_risk', 'was_spoiled', 'waste_pct', 'temp_deviation',
    'profit_margin_pct', 'profit', 'waste_cost', 'revenue',
    'handling_score', 'packaging_score', 'supplier_score', 'distribution_hours',
    'discount_pct', 'units_sold', 'days_remaining_at_purchase'
]

_COLS_KENDALL = [
    'quality_grade_num', 'handling_score', 'packaging_score',
    'supplier_score', 'spoilage_risk', 'waste_pct', 'profit_margin_pct'
]


# ── Tab 1: Matrices de correlación ────────────────────────────────────────────

def _tab_correlaciones(df: "pd.DataFrame") -> None:
    st.subheader("Matrices de Correlación")
    st.markdown(
        "Selecciona el coeficiente de correlación a visualizar. "
        "Pearson y Spearman usan el conjunto completo de variables numéricas; "
        "Kendall se aplica sobre variables ordinales."
    )

    matriz_sel = st.radio(
        "Selecciona el coeficiente:",
        ["Pearson", "Spearman", "Kendall"],
        horizontal=True
    )

    if matriz_sel in ("Pearson", "Spearman"):
        cols = [c for c in _COLS_CORR if c in df.columns]
        method = 'pearson' if matriz_sel == 'Pearson' else 'spearman'
        corr = df[cols].corr(method=method)
        titulo = f'Matriz de correlación de {matriz_sel}'
    else:
        cols = [c for c in _COLS_KENDALL if c in df.columns]
        corr = df[cols].corr(method='kendall')
        titulo = 'Matriz de correlación de Kendall (variables ordinales)'

    n = len(cols)
    fig, ax = plt.subplots(figsize=(max(8, n * 0.75), max(6, n * 0.65)))
    im = ax.imshow(corr.values, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
    plt.colorbar(im, ax=ax, label='Correlación', shrink=0.8)

    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(cols, rotation=45, ha='right', fontsize=8)
    ax.set_yticklabels(cols, fontsize=8)

    for i in range(n):
        for j in range(n):
            val = corr.iloc[i, j]
            color = 'white' if abs(val) > 0.6 else 'black'
            ax.text(j, i, f'{val:.2f}', ha='center', va='center', fontsize=6.5, color=color)

    ax.set_title(titulo, fontweight='bold', pad=12)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    with st.expander("📋 Mayores correlaciones con waste_pct"):
        if 'waste_pct' in corr.columns:
            top = corr['waste_pct'].drop('waste_pct').abs().sort_values(ascending=False).head(8)
            for var, val_abs in top.items():
                val = corr.loc[var, 'waste_pct']
                st.write(f"**{var}**: {val:+.3f}")


# ── Tab 2: Gráficos bivariantes ───────────────────────────────────────────────

def _tab_bivariantes(df: "pd.DataFrame") -> None:
    st.subheader("Gráficos Bivariantes Interbloque")

    # ── 4.1 Merma × Rentabilidad (B1 × B2) ───────────────────────────────────
    with st.expander("📌 4.1 Merma × Rentabilidad (B1 × B2)", expanded=True):
        col1, col2 = st.columns(2)

        # Scatter waste_pct vs profit_margin_pct
        with col1:
            df_m = df.sample(n=min(12000, len(df)), random_state=42)
            r_val, _ = stats.pearsonr(df['waste_pct'], df['profit_margin_pct'])
            m, b = np.polyfit(df['waste_pct'], df['profit_margin_pct'], 1)
            x_line = np.linspace(0, df['waste_pct'].quantile(0.98), 100)

            fig, ax = plt.subplots(figsize=(6, 4))
            for etq, col in [('No deteriorado', COLOR_OK), ('Deteriorado', COLOR_DETERIORADO)]:
                sub = df_m[df_m['was_spoiled_label'] == etq]
                ax.scatter(sub['waste_pct'], sub['profit_margin_pct'],
                           color=col, alpha=0.2, s=7, label=etq)
            ax.plot(x_line, m * x_line + b, color='black', linewidth=1.5, linestyle='--',
                    label=f'Tendencia (r={r_val:.3f})')
            ax.axhline(0, color='darkred', linewidth=0.8, linestyle=':')
            ax.set_title('Merma vs Margen de beneficio', fontweight='bold')
            ax.set_xlabel('waste_pct (%)')
            ax.set_ylabel('profit_margin_pct (%)')
            ax.set_xlim(-1, df['waste_pct'].quantile(0.98))
            ax.legend(fontsize=8, markerscale=2)
            ax.grid(linestyle='dashdot', alpha=0.4)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Barras agrupadas waste_cost y profit por categoría
        with col2:
            s_w = df.groupby('category')['waste_cost'].mean().round(0).astype(int)
            s_p = df.groupby('category')['profit'].mean().round(0).astype(int)
            df_bp = s_w.to_frame('Coste merma').join(s_p.to_frame('Beneficio neto'))
            df_bp = df_bp.sort_values('Coste merma', ascending=False)

            fig, ax = plt.subplots(figsize=(6, 4))
            x = np.arange(len(df_bp))
            b1 = ax.bar(x - 0.2, df_bp['Coste merma'], width=0.38,
                        color=COLOR_DETERIORADO, label='Coste merma')
            b2 = ax.bar(x + 0.2, df_bp['Beneficio neto'], width=0.38,
                        color=COLOR_OK, label='Beneficio neto')
            ax.bar_label(b1, padding=1, fmt='%d', fontsize=6, rotation=45)
            ax.bar_label(b2, padding=1, fmt='%d', fontsize=6, rotation=45)
            ax.axhline(0, color='black', linewidth=0.8)
            ax.set_xticks(x)
            ax.set_xticklabels(df_bp.index, rotation=30, ha='right', fontsize=8)
            ax.set_title('Coste merma vs Beneficio neto\npor categoría', fontweight='bold')
            ax.set_ylabel('€ por transacción (media)')
            ax.legend(fontsize=8)
            ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Boxplot profit_margin por was_spoiled
        grupos = ['No deteriorado', 'Deteriorado']
        datos_bp = [df[df['was_spoiled_label'] == g]['profit_margin_pct'].values for g in grupos]
        fig, ax = plt.subplots(figsize=(7, 4))
        bp = ax.boxplot(datos_bp, labels=grupos, patch_artist=True,
                        medianprops=dict(color='black', linewidth=2.5), showfliers=False)
        for color, caja in zip([COLOR_OK, COLOR_DETERIORADO], bp['boxes']):
            caja.set_facecolor(color)
        ax.axhline(0, color='darkred', linewidth=1.5, linestyle='--',
                   label='Umbral rentabilidad (0%)')
        ax.set_title('Margen de beneficio según estado del producto', fontweight='bold')
        ax.set_ylabel('profit_margin_pct (%)')
        ax.legend(fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # ── 4.2 Operaciones × Calidad (B3 × B1) ──────────────────────────────────
    with st.expander("📌 4.2 Operaciones × Calidad (B3 × B1)"):
        col1, col2 = st.columns(2)

        # Scatter handling_score vs waste_pct
        with col1:
            df_m = df.sample(n=min(12000, len(df)), random_state=42)
            fig, ax = plt.subplots(figsize=(6, 4))
            for g in ['A', 'B', 'C']:
                sub = df_m[df_m['quality_grade'] == g]
                ax.scatter(sub['handling_score'], sub['waste_pct'],
                           color=COLORES_GRADE[g], alpha=0.25, s=8, label=f'Grado {g}')
            m, b = np.polyfit(df['handling_score'], df['waste_pct'], 1)
            x_l = np.linspace(df['handling_score'].min(), df['handling_score'].max(), 50)
            r_h, _ = stats.pearsonr(df['handling_score'], df['waste_pct'])
            ax.plot(x_l, m * x_l + b, color='black', linewidth=1.5, linestyle='--',
                    label=f'Tendencia (r={r_h:.3f})')
            ax.set_title('Manipulación vs Desperdicio', fontweight='bold')
            ax.set_xlabel('handling_score')
            ax.set_ylabel('waste_pct (%)')
            ax.legend(fontsize=8, markerscale=2)
            ax.grid(linestyle='dashdot', alpha=0.4)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Boxplot spoilage_risk por supplier_score_cat
        with col2:
            orden_sup = ['Regular', 'Bueno', 'Excelente']
            datos_sup = [df[df['supplier_score_cat'] == g]['spoilage_risk'].values
                         for g in orden_sup if g in df['supplier_score_cat'].values]
            etiquetas_sup = [g for g in orden_sup if g in df['supplier_score_cat'].values]

            fig, ax = plt.subplots(figsize=(6, 4))
            bp = ax.boxplot(datos_sup, labels=etiquetas_sup, patch_artist=True,
                            medianprops=dict(color='black', linewidth=2), showfliers=False)
            colores_sup = [COLOR_DETERIORADO, COLOR_MEDIO, COLOR_OK][:len(etiquetas_sup)]
            for color, caja in zip(colores_sup, bp['boxes']):
                caja.set_facecolor(color)
            ax.set_title('Riesgo de deterioro por\ncategoría de proveedor', fontweight='bold')
            ax.set_xlabel('Categoría del proveedor')
            ax.set_ylabel('spoilage_risk')
            ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Barras apiladas quality_grade por distribution_hours_cat
        s = df.groupby('distribution_hours_cat')['quality_grade'].value_counts()
        df_piv = (s.reset_index()
                   .pivot(index='distribution_hours_cat', columns='quality_grade', values='count')
                   .fillna(0))
        df_piv = df_piv.reindex(index=['Rápida', 'Normal', 'Prolongada'],
                                 columns=['A', 'B', 'C']).fillna(0)
        df_piv_pct = df_piv.div(df_piv.sum(axis=1), axis=0) * 100

        fig, ax = plt.subplots(figsize=(7, 4))
        df_piv_pct.plot(kind='bar', stacked=True, ax=ax,
                        color=[COLORES_GRADE['A'], COLORES_GRADE['B'], COLORES_GRADE['C']])
        ax.set_title('Grado de calidad por tipo de distribución', fontweight='bold')
        ax.set_xlabel('Tipo de distribución')
        ax.set_ylabel('Porcentaje (%)')
        ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
        ax.legend(title='Grado', fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # ── 4.3 Estrategia Comercial × Merma (B4 × B1 & B2) ─────────────────────
    with st.expander("📌 4.3 Estrategia Comercial × Merma (B4 × B1 y B2)"):
        col1, col2 = st.columns(2)

        # Barras agrupadas waste_pct con/sin markdown por categoría
        with col1:
            s_mk = df.groupby(['category', 'markdown_applied'])['waste_pct'].mean().unstack(fill_value=0)
            s_mk.columns = ['Sin Markdown', 'Con Markdown']
            s_mk = s_mk.sort_values('Sin Markdown', ascending=False)

            fig, ax = plt.subplots(figsize=(6, 4))
            x = np.arange(len(s_mk))
            b1 = ax.bar(x - 0.2, s_mk['Sin Markdown'], width=0.38,
                        color=COLOR_OK, label='Sin Markdown')
            b2 = ax.bar(x + 0.2, s_mk['Con Markdown'], width=0.38,
                        color=COLOR_DETERIORADO, label='Con Markdown')
            ax.bar_label(b1, padding=2, labels=[f'{v:.1f}%' for v in s_mk['Sin Markdown']], fontsize=7)
            ax.bar_label(b2, padding=2, labels=[f'{v:.1f}%' for v in s_mk['Con Markdown']], fontsize=7)
            ax.set_xticks(x)
            ax.set_xticklabels(s_mk.index, rotation=30, ha='right', fontsize=8)
            ax.set_title('Merma con/sin markdown por categoría', fontweight='bold')
            ax.set_ylabel('waste_pct medio (%)')
            ax.legend(fontsize=8)
            ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Scatter discount_pct vs units_sold
        with col2:
            df_d = df[df['discount_pct'] > 0]
            df_m = df_d.sample(n=min(10000, len(df_d)), random_state=42)
            r_d, _ = stats.pearsonr(df_d['discount_pct'], df_d['units_sold'])
            m, b_coef = np.polyfit(df_d['discount_pct'], df_d['units_sold'], 1)
            x_l = np.linspace(df_d['discount_pct'].min(), df_d['discount_pct'].max(), 100)

            fig, ax = plt.subplots(figsize=(6, 4))
            ax.scatter(df_m['discount_pct'], df_m['units_sold'],
                       color=COLOR_SECUNDARIO, alpha=0.2, s=7)
            ax.plot(x_l, m * x_l + b_coef, color='black', linewidth=2, linestyle='--',
                    label=f'r = {r_d:.3f}')
            ax.set_title('Descuento vs Unidades vendidas', fontweight='bold')
            ax.set_xlabel('discount_pct')
            ax.set_ylabel('units_sold')
            ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:.0%}'))
            ax.legend(fontsize=9)
            ax.grid(linestyle='dashdot', alpha=0.4)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Barras agrupadas profit_margin por promoted × markdown
        s_comb = (df.groupby(['is_promoted_label', 'markdown_label'])['profit_margin_pct']
                    .mean().round(2))
        etiquetas = [f'{ip}\n{mk}' for ip, mk in s_comb.index]
        colores_c = [COLOR_OK if v > 0 else COLOR_DETERIORADO for v in s_comb.values]

        fig, ax = plt.subplots(figsize=(7, 4))
        barras = ax.bar(range(len(s_comb)), s_comb.values, color=colores_c)
        ax.bar_label(barras, padding=3, labels=[f'{v:.1f}%' for v in s_comb.values])
        ax.axhline(0, color='black', linewidth=0.8)
        ax.set_xticks(range(len(s_comb)))
        ax.set_xticklabels(etiquetas, fontsize=8)
        ax.set_title('Margen de beneficio según\ncombinación promocional', fontweight='bold')
        ax.set_ylabel('Margen de beneficio medio (%)')
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # ── 4.4 Dimensión Geográfica y Temporal ──────────────────────────────────
    with st.expander("📌 4.4 Dimensión Geográfica y Temporal"):
        col1, col2 = st.columns(2)

        # Heatmap profit_margin por Región × Categoría
        with col1:
            tabla = df.pivot_table(
                index='category', columns='region',
                values='profit_margin_pct', aggfunc='mean'
            )
            fig, ax = plt.subplots(figsize=(6, 5))
            im = ax.imshow(tabla.values, cmap='RdYlGn', aspect='auto', vmin=-20, vmax=40)
            plt.colorbar(im, ax=ax, label='Margen (%)', shrink=0.8)
            ax.set_xticks(range(len(tabla.columns)))
            ax.set_yticks(range(len(tabla.index)))
            ax.set_xticklabels(tabla.columns, fontsize=8, rotation=20, ha='right')
            ax.set_yticklabels(tabla.index, fontsize=8)
            for i in range(len(tabla.index)):
                for j in range(len(tabla.columns)):
                    val = tabla.iloc[i, j]
                    color = 'white' if abs(val) > 25 else 'black'
                    ax.text(j, i, f'{val:.1f}%', ha='center', va='center', fontsize=7, color=color)
            ax.set_title('Margen de beneficio\nRegión × Categoría', fontweight='bold')
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Barras: tasa deterioro por región
        with col2:
            tasa_reg = df.groupby('region')['was_spoiled'].mean().mul(100).sort_values(ascending=False)
            media_global = df['was_spoiled'].mean() * 100
            fig, ax = plt.subplots(figsize=(6, 5))
            colores_reg = [COLOR_DETERIORADO if v > media_global else COLOR_OK for v in tasa_reg.values]
            barras = ax.bar(tasa_reg.index, tasa_reg.values, color=colores_reg)
            ax.bar_label(barras, padding=3, labels=[f'{v:.1f}%' for v in tasa_reg.values])
            ax.axhline(media_global, color='black', linewidth=1.5, linestyle='--',
                       label=f'Media global ({media_global:.1f}%)')
            ax.set_title('Tasa de deterioro por región', fontweight='bold')
            ax.set_ylabel('Tasa de deterioro (%)')
            ax.legend(fontsize=8)
            ax.set_ylim(0, 30)
            ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Líneas: ingresos mensuales top-4 categorías
        dic_meses_c = {1:'Ene',2:'Feb',3:'Mar',4:'Abr',5:'May',6:'Jun',
                       7:'Jul',8:'Ago',9:'Sep',10:'Oct',11:'Nov',12:'Dic'}
        top4 = df.groupby('category')['revenue'].sum().nlargest(4).index.tolist()
        pivot = (df[df['category'].isin(top4)]
                   .groupby(['month', 'category'])['revenue'].sum()
                   .unstack(fill_value=0))
        pivot.index = [dic_meses_c[m] for m in pivot.index]

        fig, ax = plt.subplots(figsize=(10, 4))
        colores_top4 = [COLOR_PRIMARIO, COLOR_SECUNDARIO, COLOR_OK, COLOR_MEDIO]
        for i, cat in enumerate(top4):
            if cat in pivot.columns:
                ax.plot(pivot.index, pivot[cat] / 1e3, marker='o', linewidth=2.5,
                        color=colores_top4[i], label=cat, markersize=6)
        ax.set_title('Ingresos mensuales — Top 4 categorías por volumen', fontweight='bold')
        ax.set_ylabel('Ingresos (miles €)')
        ax.legend(fontsize=9)
        ax.grid(linestyle='dashdot', alpha=0.4)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # ── 4.5 Relaciones Cruzadas de Alto Valor ────────────────────────────────
    with st.expander("📌 4.5 Relaciones Cruzadas de Alto Valor"):
        col1, col2 = st.columns(2)

        # Scatter temp_deviation vs spoilage_risk
        with col1:
            df_m = df.sample(n=min(12000, len(df)), random_state=42)
            fig, ax = plt.subplots(figsize=(6, 4))
            for g in ['A', 'B', 'C']:
                sub = df_m[df_m['quality_grade'] == g]
                ax.scatter(sub['temp_deviation'], sub['spoilage_risk'],
                           color=COLORES_GRADE[g], alpha=0.2, s=7, label=f'Grado {g}')
            ax.set_title('Desviación temp. vs Riesgo deterioro', fontweight='bold')
            ax.set_xlabel('temp_deviation (°C)')
            ax.set_ylabel('spoilage_risk')
            ax.legend(fontsize=8, markerscale=2)
            ax.grid(linestyle='dashdot', alpha=0.4)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Scatter days_remaining vs waste_pct (submuestreo 12000)
        with col2:
            df_m = df.sample(n=min(12000, len(df)), random_state=42)
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.scatter(df_m['days_remaining_at_purchase'], df_m['waste_pct'],
                       color=COLOR_PRIMARIO, alpha=0.15, s=7)
            ax.set_title('Días restantes al comprar vs Desperdicio', fontweight='bold')
            ax.set_xlabel('days_remaining_at_purchase')
            ax.set_ylabel('waste_pct (%)')
            ax.set_xlim(-5, df['days_remaining_at_purchase'].quantile(0.95))
            ax.grid(linestyle='dashdot', alpha=0.4)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        col3, col4 = st.columns(2)

        # Barras: tasa deterioro con/sin promoción
        with col3:
            s_promo = df.groupby('is_promoted_label')['was_spoiled'].mean().mul(100)
            fig, ax = plt.subplots(figsize=(6, 4))
            colores_pr = [COLOR_PRIMARIO, COLOR_MEDIO]
            barras = ax.bar(s_promo.index, s_promo.values, color=colores_pr)
            ax.bar_label(barras, padding=3, labels=[f'{v:.1f}%' for v in s_promo.values])
            ax.axhline(df['was_spoiled'].mean() * 100, color='black', linewidth=1.5, linestyle='--',
                       label='Media global')
            ax.set_title('Tasa deterioro con/sin promoción', fontweight='bold')
            ax.set_ylabel('Tasa de deterioro (%)')
            ax.set_ylim(0, 30)
            ax.legend(fontsize=8)
            ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Heatmap spoilage_risk medio Categoría × supplier_score_cat
        with col4:
            tabla_sp = df.pivot_table(
                index='category', columns='supplier_score_cat',
                values='spoilage_risk', aggfunc='mean'
            )
            cols_ord = [c for c in ['Regular', 'Bueno', 'Excelente'] if c in tabla_sp.columns]
            tabla_sp = tabla_sp[cols_ord]

            fig, ax = plt.subplots(figsize=(6, 4))
            im = ax.imshow(tabla_sp.values, cmap='YlOrRd', aspect='auto')
            plt.colorbar(im, ax=ax, label='spoilage_risk medio', shrink=0.8)
            ax.set_xticks(range(len(tabla_sp.columns)))
            ax.set_yticks(range(len(tabla_sp.index)))
            ax.set_xticklabels(tabla_sp.columns, fontsize=9)
            ax.set_yticklabels(tabla_sp.index, fontsize=8)
            for i in range(len(tabla_sp.index)):
                for j in range(len(tabla_sp.columns)):
                    val = tabla_sp.iloc[i, j]
                    ax.text(j, i, f'{val:.2f}', ha='center', va='center', fontsize=7, color='black')
            ax.set_title('Riesgo de deterioro\nCategoría × Proveedor', fontweight='bold')
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Boxplot waste_pct por categoría (todos en un gráfico)
        cats_ord = (df.groupby('category')['waste_pct'].median()
                      .sort_values(ascending=False).index.tolist())
        datos_wp = [df[df['category'] == c]['waste_pct'].values for c in cats_ord]

        fig, ax = plt.subplots(figsize=(12, 5))
        bp = ax.boxplot(datos_wp, labels=cats_ord, patch_artist=True,
                        medianprops=dict(color='black', linewidth=2), showfliers=False)
        for i, caja in enumerate(bp['boxes']):
            caja.set_facecolor(COLORES_CAT[i % len(COLORES_CAT)])
        ax.set_title('Distribución del desperdicio (waste_pct) por categoría', fontweight='bold')
        ax.set_ylabel('waste_pct (%)')
        ax.set_xticklabels(cats_ord, rotation=20, ha='right', fontsize=9)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)


# ── Tab 3: Inferencia estadística ─────────────────────────────────────────────

def _tab_inferencia(df: "pd.DataFrame") -> None:
    st.subheader("Inferencia Estadística")
    st.markdown(
        "Contrastes de hipótesis sobre el dataset filtrado actual. "
        "Los resultados se actualizan automáticamente con los filtros del panel lateral."
    )

    # ── Análisis 1: IC para profit_margin_pct ─────────────────────────────────
    with st.expander("📊 Análisis 1 — Intervalo de confianza para profit_margin_pct", expanded=True):
        st.markdown(
            "**H₀:** El margen de beneficio medio poblacional es 0%  \n"
            "**H₁:** El margen de beneficio medio poblacional ≠ 0%  \n"
            "Nivel de confianza: 95%"
        )

        muestra = df['profit_margin_pct'].dropna()
        n = len(muestra)
        media = muestra.mean()
        desv = muestra.std(ddof=1)
        error = desv / np.sqrt(n)
        ic = stats.t.interval(0.95, df=n - 1, loc=media, scale=error)
        t_stat, p_val = stats.ttest_1samp(muestra, popmean=0)

        col1, col2 = st.columns([2, 1])
        with col1:
            x_curve = np.linspace(muestra.quantile(0.01), muestra.quantile(0.99), 200)
            y_curve = stats.norm.pdf(x_curve, media, desv)

            fig, ax = plt.subplots(figsize=(7, 4))
            ax.hist(muestra, bins=50, color='#F97316', edgecolor='white', alpha=0.7, density=True)
            ax.plot(x_curve, y_curve, color='black', linewidth=2, label='Curva normal')
            ax.axvline(ic[0], color=COLOR_OK, linewidth=2, linestyle='--',
                       label=f'IC 95%: [{ic[0]:.1f}%, {ic[1]:.1f}%]')
            ax.axvline(ic[1], color=COLOR_OK, linewidth=2, linestyle='--')
            ax.axvline(0, color='darkred', linewidth=1.5, linestyle=':', label='H₀: μ = 0%')
            ax.axvline(media, color=COLOR_PRIMARIO, linewidth=2, label=f'Media = {media:.1f}%')
            ax.set_title('Distribución del margen de beneficio con IC al 95%', fontweight='bold')
            ax.set_xlabel('profit_margin_pct (%)')
            ax.set_ylabel('Densidad')
            ax.set_xlim(muestra.quantile(0.01), muestra.quantile(0.99))
            ax.legend(fontsize=7)
            ax.grid(axis='y', linestyle='dashdot', alpha=0.4)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.dataframe(
                {
                    'Estadístico': ['n', 'Media', 'Desv. típica', 'IC inferior 95%',
                                    'IC superior 95%', 't-stat', 'p-valor'],
                    'Valor': [f'{n:,}', f'{media:.2f}%', f'{desv:.2f}%',
                               f'{ic[0]:.2f}%', f'{ic[1]:.2f}%',
                               f'{t_stat:.4f}', f'{p_val:.2e}']
                },
                use_container_width=True, hide_index=True
            )

        if p_val < 0.05:
            st.success(f"✅ Se rechaza H₀ (p = {p_val:.2e} < 0,05). El margen medio es estadísticamente distinto de 0%.")
        else:
            st.info(f"ℹ️ No se rechaza H₀ (p = {p_val:.2e} ≥ 0,05).")

    # ── Análisis 2: t de Welch — ¿markdown reduce la merma? ──────────────────
    with st.expander("📊 Análisis 2 — t de Welch: ¿El markdown reduce la merma?"):
        st.markdown(
            "**H₀:** La merma media sin markdown ≤ merma media con markdown  \n"
            "**H₁:** La merma media sin markdown > merma media con markdown  \n"
            "*(prueba unilateral — ¿el grupo 0 tiene mayor merma que el grupo 1?)*"
        )

        g0 = df[df['markdown_applied'] == 0]['waste_pct']
        g1 = df[df['markdown_applied'] == 1]['waste_pct']
        t2, p2 = stats.ttest_ind(g0, g1, equal_var=False, alternative='greater')

        col1, col2 = st.columns([2, 1])
        with col1:
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.hist(g0.sample(n=min(5000, len(g0)), random_state=1),
                    bins=30, color=COLOR_OK, alpha=0.55, edgecolor='white', label='Sin Markdown', density=True)
            ax.hist(g1.sample(n=min(5000, len(g1)), random_state=1),
                    bins=30, color=COLOR_DETERIORADO, alpha=0.55, edgecolor='white', label='Con Markdown', density=True)
            ax.axvline(g0.mean(), color=COLOR_OK, linewidth=2, linestyle='--',
                       label=f'Media sin MD: {g0.mean():.1f}%')
            ax.axvline(g1.mean(), color=COLOR_DETERIORADO, linewidth=2, linestyle='--',
                       label=f'Media con MD: {g1.mean():.1f}%')
            ax.set_title('Distribución de la merma con/sin markdown', fontweight='bold')
            ax.set_xlabel('waste_pct (%)')
            ax.set_ylabel('Densidad')
            ax.legend(fontsize=8)
            ax.grid(axis='y', linestyle='dashdot', alpha=0.4)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.dataframe(
                {
                    'Grupo': ['Sin Markdown', 'Con Markdown'],
                    'n': [f'{len(g0):,}', f'{len(g1):,}'],
                    'Media (%)': [f'{g0.mean():.2f}', f'{g1.mean():.2f}'],
                    'Desv. (%)': [f'{g0.std():.2f}', f'{g1.std():.2f}'],
                },
                use_container_width=True, hide_index=True
            )
            st.write(f"**t-stat:** {t2:.4f}")
            st.write(f"**p-valor:** {p2:.4e}")

        if p2 < 0.05:
            st.success(f"✅ Se rechaza H₀ (p = {p2:.2e}). El markdown reduce significativamente la merma.")
        else:
            st.info(f"ℹ️ No se rechaza H₀ (p = {p2:.2e}). Diferencia no significativa con los filtros actuales.")

    # ── Análisis 3: Chi-cuadrado — was_spoiled × category ────────────────────
    with st.expander("📊 Análisis 3 — Chi-cuadrado: deterioro × categoría"):
        st.markdown(
            "**H₀:** El estado del producto (deteriorado/no deteriorado) es independiente de la categoría.  \n"
            "**H₁:** Existe asociación significativa entre deterioro y categoría."
        )

        tabla = df.pivot_table(
            index='category', columns='was_spoiled',
            values='product_id' if 'product_id' in df.columns else 'waste_pct',
            aggfunc='count'
        ).fillna(0).astype(int)
        tabla.columns = ['No deteriorado', 'Deteriorado']

        chi2, p3, gl, esperada = stats.chi2_contingency(tabla.values)

        col1, col2 = st.columns([3, 1])
        with col1:
            tasa_real = tabla['Deteriorado'] / (tabla.sum(axis=1)) * 100
            tasa_esperada = (esperada[:, 1] / esperada.sum(axis=1)) * 100

            fig, ax = plt.subplots(figsize=(9, 4))
            x = np.arange(len(tabla.index))
            b1 = ax.bar(x - 0.2, tasa_real.values, width=0.38,
                        color=COLOR_DETERIORADO, label='Tasa real')
            b2 = ax.bar(x + 0.2, tasa_esperada, width=0.38,
                        color=COLOR_NEUTRO, label='Tasa esperada bajo H₀', alpha=0.7)
            ax.bar_label(b1, padding=2, labels=[f'{v:.1f}%' for v in tasa_real.values], fontsize=8)
            ax.bar_label(b2, padding=2, labels=[f'{v:.1f}%' for v in tasa_esperada], fontsize=8)
            ax.set_title('Tasa de deterioro real vs esperada bajo H₀ por categoría', fontweight='bold')
            ax.set_xticks(x)
            ax.set_xticklabels(tabla.index, rotation=30, ha='right', fontsize=8)
            ax.set_ylabel('Tasa de deterioro (%)')
            ax.legend(fontsize=9)
            ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.dataframe(
                {
                    'Estadístico': ['χ²', 'p-valor', 'Grados de libertad'],
                    'Valor': [f'{chi2:.2f}', f'{p3:.2e}', f'{gl}']
                },
                use_container_width=True, hide_index=True
            )

        if p3 < 0.05:
            st.success(f"✅ Se rechaza H₀ (p = {p3:.2e}). Hay asociación significativa entre categoría y deterioro.")
        else:
            st.info(f"ℹ️ No se rechaza H₀ (p = {p3:.2e}).")

        st.subheader("Tabla de contingencia")
        st.dataframe(tabla, use_container_width=True)


# ── Función principal ──────────────────────────────────────────────────────────

def mostrar_interbloque(df: "pd.DataFrame", df_global: "pd.DataFrame") -> None:
    st.title("🔗 Análisis Global Interbloque")
    st.markdown(
        "Exploración de las relaciones cruzadas entre las cuatro dimensiones del negocio: "
        "calidad, rentabilidad, logística y estrategia comercial."
    )

    tab1, tab2, tab3 = st.tabs([
        "🔗 Matrices de Correlación",
        "📊 Gráficos Bivariantes Interbloque",
        "📐 Inferencia Estadística"
    ])

    with tab1:
        _tab_correlaciones(df)

    with tab2:
        _tab_bivariantes(df)

    with tab3:
        _tab_inferencia(df)


# Avoid NameError for type hints used as strings
try:
    import pandas as _pd
except ImportError:
    pass
