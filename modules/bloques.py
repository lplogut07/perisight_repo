import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from scipy import stats

from modules.carga_datos import (
    COLORES_CAT, COLORES_GRADE,
    COLOR_DETERIORADO, COLOR_OK, COLOR_MEDIO, COLOR_PRIMARIO, COLOR_SECUNDARIO
)

_ORDEN_GRADES = ['A', 'B', 'C']
_COLORES_GRADES = [COLORES_GRADE[g] for g in _ORDEN_GRADES]


# ── Bloque 1 ───────────────────────────────────────────────────────────────────

def _b1_charts(df: "pd.DataFrame") -> None:
    st.markdown("#### Variables de trabajo")
    st.markdown(
        "| Variable | Descripción |\n|---|---|\n"
        "| `spoilage_risk` | Score de riesgo de deterioro (0–1) |\n"
        "| `was_spoiled` | Producto deteriorado (binario) |\n"
        "| `waste_pct` | Porcentaje de desperdicio |\n"
        "| `temp_deviation` | Desviación de temperatura ideal |\n"
        "| `shelf_life_days` | Días de vida útil del producto |\n"
        "| `days_until_expiry` | Días hasta caducidad |\n"
        "| `units_wasted` | Unidades desperdiciadas |"
    )

    col1, col2 = st.columns(2)

    # Histograma waste_pct
    with col1:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.hist(df['waste_pct'], bins=25, color='#D9BD82', edgecolor='white')
        media_wp = df['waste_pct'].mean()
        ax.axvline(media_wp, color='black', linewidth=2, linestyle='--',
                   label=f'Media: {media_wp:.1f}%')
        ax.set_title('Distribución del porcentaje de desperdicio', fontweight='bold')
        ax.set_xlabel('waste_pct (%)')
        ax.set_ylabel('Frecuencia')
        ax.legend(fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Distribución asimétrica positiva: la mayoría tiene desperdicio bajo, con cola de casos extremos.")

    # Boxplot waste_pct por quality_grade
    with col2:
        datos = [df[df['quality_grade'] == g]['waste_pct'].values for g in _ORDEN_GRADES]
        fig, ax = plt.subplots(figsize=(6, 4))
        bp = ax.boxplot(datos, labels=_ORDEN_GRADES, patch_artist=True,
                        medianprops=dict(color='black', linewidth=2),
                        showfliers=False)
        for color, caja in zip(_COLORES_GRADES, bp['boxes']):
            caja.set_facecolor(color)
        ax.set_title('Desperdicio (waste_pct) por grado de calidad', fontweight='bold')
        ax.set_xlabel('Grado de calidad')
        ax.set_ylabel('waste_pct (%)')
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Los productos de grado C acumulan mayor desperdicio que los de grado A.")

    col3, col4 = st.columns(2)

    # Scatter temp_deviation vs spoilage_risk
    with col3:
        df_m = df.sample(n=min(10000, len(df)), random_state=42)
        colores_grade_scatter = df_m['quality_grade'].map(COLORES_GRADE)
        fig, ax = plt.subplots(figsize=(6, 4))
        for g in _ORDEN_GRADES:
            sub = df_m[df_m['quality_grade'] == g]
            ax.scatter(sub['temp_deviation'], sub['spoilage_risk'],
                       color=COLORES_GRADE[g], alpha=0.3, s=8, label=f'Grado {g}')
        ax.set_title('Desviación de temperatura vs Riesgo de deterioro', fontweight='bold')
        ax.set_xlabel('temp_deviation (°C)')
        ax.set_ylabel('spoilage_risk')
        ax.legend(fontsize=8, markerscale=2)
        ax.grid(linestyle='dashdot', alpha=0.4)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("A mayor desviación térmica, mayor riesgo de deterioro. Los productos grado C se concentran en zonas de alto riesgo.")

    # Barras: tasa deterioro por categoría
    with col4:
        tasa = df.groupby('category')['was_spoiled'].mean().mul(100).sort_values(ascending=False)
        media_global = df['was_spoiled'].mean() * 100
        fig, ax = plt.subplots(figsize=(6, 4))
        colores = [COLOR_DETERIORADO if v > media_global else COLOR_OK for v in tasa.values]
        barras = ax.bar(tasa.index, tasa.values, color=colores)
        ax.bar_label(barras, padding=2, labels=[f'{v:.1f}%' for v in tasa.values], fontsize=8)
        ax.axhline(media_global, color='black', linewidth=1.5, linestyle='--',
                   label=f'Media global ({media_global:.1f}%)')
        ax.set_title('Tasa de deterioro por categoría', fontweight='bold')
        ax.set_ylabel('Tasa de deterioro (%)')
        ax.set_xticklabels(tasa.index, rotation=30, ha='right', fontsize=8)
        ax.legend(fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Seafood y Ready_to_Eat lideran la tasa de deterioro por su alta perecibilidad.")

    # Boxplot days_until_expiry por was_spoiled_label
    grupos_sp = ['No deteriorado', 'Deteriorado']
    datos_exp = [df[df['was_spoiled_label'] == g]['days_until_expiry'].values for g in grupos_sp]
    fig, ax = plt.subplots(figsize=(7, 4))
    bp = ax.boxplot(datos_exp, labels=grupos_sp, patch_artist=True,
                    medianprops=dict(color='black', linewidth=2), showfliers=False)
    colores_sp = [COLOR_OK, COLOR_DETERIORADO]
    for color, caja in zip(colores_sp, bp['boxes']):
        caja.set_facecolor(color)
    ax.set_title('Días hasta caducidad según estado del producto', fontweight='bold')
    ax.set_ylabel('days_until_expiry (días)')
    ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("Los productos deteriorados tenían menos días hasta caducidad al momento de la transacción.")

    with st.success("✅ **Hallazgos clave del Bloque 1**"):
        pass
    st.success(
        "**Hallazgos clave del Bloque 1:**\n\n"
        "• Los eventos de abuso térmico tienen relación casi monótona con la tasa de spoilage.\n"
        "• `spoilage_sensitivity` es el predictor más discriminante del desperdicio.\n"
        "• La tasa de spoilage varía más por categoría que por región.\n"
        "• `days_until_expiry` tiene correlación negativa con el desperdicio: más margen temporal = menos pérdidas."
    )


# ── Bloque 2 ───────────────────────────────────────────────────────────────────

def _b2_charts(df: "pd.DataFrame") -> None:
    st.markdown("#### Variables de trabajo")
    st.markdown(
        "| Variable | Descripción |\n|---|---|\n"
        "| `profit_margin_pct` | Margen de beneficio (%) |\n"
        "| `profit` | Beneficio neto (€) |\n"
        "| `waste_cost` | Coste de merma (€) |\n"
        "| `revenue` | Ingresos por transacción (€) |\n"
        "| `base_price` / `cost_price` / `selling_price` | Estructura de precios |\n"
        "| `units_sold` | Unidades vendidas |"
    )

    col1, col2 = st.columns(2)

    # Histograma profit_margin_pct + curva normal
    with col1:
        muestra = df['profit_margin_pct'].dropna()
        n, media, desv = len(muestra), muestra.mean(), muestra.std(ddof=1)
        fig, ax = plt.subplots(figsize=(6, 4))
        counts, bins, _ = ax.hist(muestra, bins=50, color='#F97316',
                                   edgecolor='white', alpha=0.8, density=True)
        x_curve = np.linspace(muestra.quantile(0.01), muestra.quantile(0.99), 200)
        y_curve = stats.norm.pdf(x_curve, media, desv)
        ax.plot(x_curve, y_curve, color='black', linewidth=2, label='Curva normal')
        ax.axvline(media, color='red', linewidth=1.5, linestyle='--',
                   label=f'Media: {media:.1f}%')
        ax.axvline(0, color='darkred', linewidth=1.2, linestyle=':', label='Rentabilidad = 0%')
        ax.set_title('Distribución del margen de beneficio', fontweight='bold')
        ax.set_xlabel('profit_margin_pct (%)')
        ax.set_ylabel('Densidad')
        ax.set_xlim(muestra.quantile(0.01), muestra.quantile(0.99))
        ax.legend(fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption(f"Media: {media:.1f}% | σ: {desv:.1f}% | Asimetría negativa pronunciada por outliers extremos.")

    # Scatter waste_pct vs profit_margin_pct
    with col2:
        df_m = df.sample(n=min(12000, len(df)), random_state=42)
        fig, ax = plt.subplots(figsize=(6, 4))
        for etiqueta, color in [('No deteriorado', COLOR_OK), ('Deteriorado', COLOR_DETERIORADO)]:
            sub = df_m[df_m['was_spoiled_label'] == etiqueta]
            ax.scatter(sub['waste_pct'], sub['profit_margin_pct'],
                       color=color, alpha=0.25, s=8, label=etiqueta)
        # Tendencia
        r_val, _ = stats.pearsonr(df['waste_pct'], df['profit_margin_pct'])
        m, b = np.polyfit(df['waste_pct'], df['profit_margin_pct'], 1)
        x_line = np.linspace(0, df['waste_pct'].quantile(0.99), 100)
        ax.plot(x_line, m * x_line + b, color='black', linewidth=1.5,
                linestyle='--', label=f'Tendencia (r={r_val:.3f})')
        ax.axhline(0, color='black', linewidth=0.8, linestyle='-')
        ax.set_title('Merma vs Margen de beneficio', fontweight='bold')
        ax.set_xlabel('waste_pct (%)')
        ax.set_ylabel('profit_margin_pct (%)')
        ax.set_xlim(-2, df['waste_pct'].quantile(0.99))
        ax.legend(fontsize=8, markerscale=2)
        ax.grid(linestyle='dashdot', alpha=0.4)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("A mayor porcentaje de merma, peor margen. Los productos deteriorados se concentran en la esquina inferior derecha.")

    col3, col4 = st.columns(2)

    # Barras agrupadas: waste_cost y profit por categoría
    with col3:
        s_waste = df.groupby('category')['waste_cost'].mean().round(0).astype(int)
        s_profit = df.groupby('category')['profit'].mean().round(0).astype(int)
        df_med = s_waste.to_frame('Coste merma').join(s_profit.to_frame('Beneficio neto'))
        df_med = df_med.sort_values('Coste merma', ascending=False)

        fig, ax = plt.subplots(figsize=(6, 4))
        x = np.arange(len(df_med))
        w = 0.38
        b1 = ax.bar(x - w / 2, df_med['Coste merma'], width=w,
                    color=COLOR_DETERIORADO, label='Coste merma (€)')
        b2 = ax.bar(x + w / 2, df_med['Beneficio neto'], width=w,
                    color=COLOR_OK, label='Beneficio neto (€)')
        ax.bar_label(b1, padding=2, fmt='%d', fontsize=6, rotation=45)
        ax.bar_label(b2, padding=2, fmt='%d', fontsize=6, rotation=45)
        ax.axhline(0, color='black', linewidth=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(df_med.index, rotation=30, ha='right', fontsize=8)
        ax.set_title('Coste de merma vs Beneficio neto\npor categoría', fontweight='bold')
        ax.set_ylabel('€ por transacción (media)')
        ax.legend(fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Boxplot profit_margin_pct por was_spoiled_label
    with col4:
        grupos = ['No deteriorado', 'Deteriorado']
        datos_bp = [df[df['was_spoiled_label'] == g]['profit_margin_pct'].values for g in grupos]
        fig, ax = plt.subplots(figsize=(6, 4))
        bp = ax.boxplot(datos_bp, labels=grupos, patch_artist=True,
                        medianprops=dict(color='black', linewidth=2.5), showfliers=False)
        for color, caja in zip([COLOR_OK, COLOR_DETERIORADO], bp['boxes']):
            caja.set_facecolor(color)
        ax.axhline(0, color='darkred', linewidth=1.5, linestyle='--',
                   label='Umbral rentabilidad (0%)')
        ax.set_title('Margen de beneficio según\nestado del producto', fontweight='bold')
        ax.set_ylabel('profit_margin_pct (%)')
        ax.legend(fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Los productos deteriorados tienen margen medio próximo a 0% o negativo. Los no deteriorados alcanzan ~27% de mediana.")

    st.success(
        "**Hallazgos clave del Bloque 2:**\n\n"
        "• Ready_to_Eat es la única categoría con margen medio negativo (-11,5%).\n"
        "• Los productos deteriorados tienen 22 puntos porcentuales menos de margen.\n"
        "• El markdown reduce la merma pero destruye el margen (-17% vs +27%).\n"
        "• El 21% de todas las transacciones generan pérdidas."
    )


# ── Bloque 3 ───────────────────────────────────────────────────────────────────

def _b3_charts(df: "pd.DataFrame") -> None:
    st.markdown("#### Variables de trabajo")
    st.markdown(
        "| Variable | Descripción |\n|---|---|\n"
        "| `daily_demand` | Demanda diaria del producto |\n"
        "| `demand_variability` | Variabilidad de la demanda (0–0.5) |\n"
        "| `distribution_hours` | Horas de distribución |\n"
        "| `handling_score` | Puntuación de manipulación (4–10) |\n"
        "| `packaging_score` | Puntuación del empaque (5–10) |\n"
        "| `supplier_score` | Puntuación del proveedor (6–10) |\n"
        "| `quality_grade` | Grado de calidad final (A/B/C) |"
    )

    # Boxplots de scores por quality_grade
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    vars_scores = [
        ('handling_score', 'Puntuación de manipulación'),
        ('packaging_score', 'Puntuación del empaque'),
        ('supplier_score', 'Puntuación del proveedor'),
    ]
    for i, (var, titulo) in enumerate(vars_scores):
        datos = [df[df['quality_grade'] == g][var].values for g in _ORDEN_GRADES]
        bp = axes[i].boxplot(datos, labels=_ORDEN_GRADES, patch_artist=True,
                             medianprops=dict(color='black', linewidth=2))
        for color, caja in zip(_COLORES_GRADES, bp['boxes']):
            caja.set_facecolor(color)
        axes[i].set_title(f'{titulo}\npor grado de calidad', fontweight='bold', fontsize=9)
        axes[i].set_xlabel('Grado de calidad')
        axes[i].set_ylabel(var)
        axes[i].grid(axis='y', linestyle='dashdot', alpha=0.6)
    fig.suptitle('Factores operativos según el grado de calidad del producto', fontweight='bold')
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("El handling_score es el factor más discriminante: los productos grado A tienen manipulación notablemente mejor que los grado C.")

    col1, col2 = st.columns(2)

    # Barras apiladas: quality_grade por distribution_hours_cat
    with col1:
        s = df.groupby('distribution_hours_cat')['quality_grade'].value_counts()
        df_aux = s.reset_index()
        df_pivot = df_aux.pivot(
            index='distribution_hours_cat', columns='quality_grade', values='count'
        ).fillna(0)
        df_pivot = df_pivot.reindex(index=['Rápida', 'Normal', 'Prolongada'],
                                     columns=['A', 'B', 'C']).fillna(0)
        df_pivot_pct = df_pivot.div(df_pivot.sum(axis=1), axis=0) * 100

        fig, ax = plt.subplots(figsize=(6, 4))
        df_pivot_pct.plot(kind='bar', stacked=True, ax=ax,
                          color=[COLORES_GRADE['A'], COLORES_GRADE['B'], COLORES_GRADE['C']])
        ax.set_title('Grado de calidad por\ntipo de distribución', fontweight='bold')
        ax.set_xlabel('Tipo de distribución')
        ax.set_ylabel('Porcentaje (%)')
        ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
        ax.legend(title='Grado', fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("El tiempo de distribución no discrimina el grado de calidad: las proporciones son similares en los tres tipos.")

    # Barras: demanda media por categoría
    with col2:
        demanda_cat = (
            df.groupby('category')['daily_demand']
            .mean()
            .sort_values(ascending=False)
            .round(0)
            .astype(int)
        )
        fig, ax = plt.subplots(figsize=(6, 4))
        colores_d = COLORES_CAT[:len(demanda_cat)]
        barras = ax.bar(demanda_cat.index, demanda_cat.values, color=colores_d)
        ax.bar_label(barras, padding=2, fontsize=8)
        ax.set_title('Demanda diaria media por categoría', fontweight='bold')
        ax.set_ylabel('Unidades / día (media)')
        ax.set_xticklabels(demanda_cat.index, rotation=30, ha='right', fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Ready_to_Eat y Bakery lideran la demanda diaria; Pharmaceuticals y Frozen_Meals tienen rotación muy baja.")

    # Barras: distribución de supplier_score_cat
    s_sup = df['supplier_score_cat'].value_counts()
    orden_sup = ['Excelente', 'Bueno', 'Regular']
    s_sup = s_sup.reindex([o for o in orden_sup if o in s_sup.index])
    s_sup_pct = (s_sup / s_sup.sum() * 100).round(2)
    colores_sup = [COLOR_OK, COLOR_PRIMARIO, COLOR_MEDIO]

    fig, ax = plt.subplots(figsize=(7, 4))
    barras = ax.bar(s_sup_pct.index, s_sup_pct.values, color=colores_sup)
    ax.bar_label(barras, padding=3, labels=[f'{v:.1f}%' for v in s_sup_pct.values])
    ax.set_title('Distribución de la valoración de proveedores', fontweight='bold')
    ax.set_xlabel('Categoría del proveedor')
    ax.set_ylabel('Porcentaje (%)')
    ax.set_ylim(0, 60)
    ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("Los proveedores se distribuyen casi a partes iguales entre Excelente y Regular. El grupo Regular es candidato a revisión de contrato.")

    st.success(
        "**Hallazgos clave del Bloque 3:**\n\n"
        "• El `handling_score` es el factor operativo más asociado a la calidad del producto.\n"
        "• El tiempo de distribución no deteriora el empaque ni la calidad final.\n"
        "• La demanda es muy heterogénea entre categorías pero estable a lo largo del año.\n"
        "• Los puntajes operativos son homogéneos entre las cinco regiones."
    )


# ── Bloque 4 ───────────────────────────────────────────────────────────────────

def _b4_charts(df: "pd.DataFrame") -> None:
    st.markdown("#### Variables de trabajo")
    st.markdown(
        "| Variable | Descripción |\n|---|---|\n"
        "| `markdown_applied` | ¿Se aplicó markdown? (binario) |\n"
        "| `discount_pct` | Descuento aplicado (0–1) |\n"
        "| `is_promoted` | ¿Producto en promoción? (binario) |\n"
        "| `day_of_week` | Día de la semana (0=Lunes) |\n"
        "| `is_weekend` | ¿Fin de semana? (binario) |\n"
        "| `month` | Mes de la transacción |"
    )

    col1, col2 = st.columns(2)

    # Barras agrupadas: waste_pct con/sin markdown por categoría
    with col1:
        s_mk = df.groupby(['category', 'markdown_applied'])['waste_pct'].mean().unstack(fill_value=0)
        s_mk.columns = ['Sin Markdown', 'Con Markdown']
        s_mk = s_mk.sort_values('Sin Markdown', ascending=False)

        fig, ax = plt.subplots(figsize=(6, 4))
        x = np.arange(len(s_mk))
        w = 0.38
        b1 = ax.bar(x - w / 2, s_mk['Sin Markdown'], width=w,
                    color=COLOR_OK, label='Sin Markdown')
        b2 = ax.bar(x + w / 2, s_mk['Con Markdown'], width=w,
                    color=COLOR_DETERIORADO, label='Con Markdown')
        ax.bar_label(b1, padding=2, labels=[f'{v:.1f}%' for v in s_mk['Sin Markdown']], fontsize=7)
        ax.bar_label(b2, padding=2, labels=[f'{v:.1f}%' for v in s_mk['Con Markdown']], fontsize=7)
        ax.set_xticks(x)
        ax.set_xticklabels(s_mk.index, rotation=30, ha='right', fontsize=8)
        ax.set_title('Merma media con/sin markdown\npor categoría', fontweight='bold')
        ax.set_ylabel('waste_pct medio (%)')
        ax.legend(fontsize=8)
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("El markdown reduce la merma pero con un coste de margen muy elevado.")

    # Barras agrupadas: profit_margin por is_promoted × markdown
    with col2:
        s_comb = df.groupby(['is_promoted_label', 'markdown_label'])['profit_margin_pct'].mean().round(2)
        etiquetas = [f'{ip}\n{mk}' for ip, mk in s_comb.index]
        colores_comb = [COLOR_OK, COLOR_PRIMARIO, COLOR_DETERIORADO, COLOR_DETERIORADO]

        fig, ax = plt.subplots(figsize=(6, 4))
        barras = ax.bar(range(len(s_comb)), s_comb.values, color=colores_comb[:len(s_comb)])
        ax.bar_label(barras, padding=3, labels=[f'{v:.1f}%' for v in s_comb.values], fontsize=9)
        ax.axhline(0, color='black', linewidth=0.8)
        ax.set_xticks(range(len(s_comb)))
        ax.set_xticklabels(etiquetas, fontsize=8)
        ax.set_title('Margen de beneficio medio según\ncombinación promocional', fontweight='bold')
        ax.set_ylabel('Margen de beneficio medio (%)')
        ax.grid(axis='y', linestyle='dashdot', alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Las transacciones con markdown generan margen negativo. Sin markdown, el margen es positivo independientemente de la promoción.")

    col3, col4 = st.columns(2)

    # Scatter discount_pct vs units_sold + tendencia
    with col3:
        df_con_desc = df[df['discount_pct'] > 0].copy()
        df_m = df_con_desc.sample(n=min(10000, len(df_con_desc)), random_state=42)
        r_val, _ = stats.pearsonr(df_con_desc['discount_pct'], df_con_desc['units_sold'])
        m, b = np.polyfit(df_con_desc['discount_pct'], df_con_desc['units_sold'], 1)
        x_line = np.linspace(df_con_desc['discount_pct'].min(), df_con_desc['discount_pct'].max(), 100)

        fig, ax = plt.subplots(figsize=(6, 4))
        ax.scatter(df_m['discount_pct'], df_m['units_sold'],
                   color=COLOR_SECUNDARIO, alpha=0.2, s=8)
        ax.plot(x_line, m * x_line + b, color='black', linewidth=2, linestyle='--',
                label=f'Tendencia (r = {r_val:.3f})')
        ax.set_title('¿Mayor descuento = más unidades vendidas?', fontweight='bold')
        ax.set_xlabel('Descuento aplicado (discount_pct)')
        ax.set_ylabel('Unidades vendidas (units_sold)')
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:.0%}'))
        ax.legend(fontsize=8)
        ax.grid(linestyle='dashdot', alpha=0.4)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption(f"Correlación prácticamente nula (r={r_val:.3f}): ofrecer más descuento no garantiza vender más unidades.")

    # Barras + líneas: ingresos mensuales top-4 categorías
    with col4:
        top4 = df.groupby('category')['revenue'].sum().nlargest(4).index.tolist()
        dic_meses_cortos = {
            1: 'Ene', 2: 'Feb', 3: 'Mar', 4: 'Abr', 5: 'May', 6: 'Jun',
            7: 'Jul', 8: 'Ago', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dic'
        }
        df_top = df[df['category'].isin(top4)].copy()
        pivot = df_top.groupby(['month', 'category'])['revenue'].sum().unstack(fill_value=0)
        pivot.index = [dic_meses_cortos[m] for m in pivot.index]

        fig, ax = plt.subplots(figsize=(6, 4))
        colores_top4 = [COLOR_PRIMARIO, COLOR_SECUNDARIO, COLOR_OK, COLOR_MEDIO]
        for i, cat in enumerate(top4):
            if cat in pivot.columns:
                ax.plot(pivot.index, pivot[cat] / 1e3, marker='o', linewidth=2,
                        color=colores_top4[i], label=cat, markersize=5)
        ax.set_title('Ingresos mensuales — Top 4 categorías', fontweight='bold')
        ax.set_xlabel('Mes')
        ax.set_ylabel('Ingresos (miles €)')
        ax.legend(fontsize=8)
        ax.grid(linestyle='dashdot', alpha=0.4)
        plt.xticks(rotation=30)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Los ingresos se distribuyen de forma relativamente estable a lo largo del año sin picos estacionales marcados.")

    st.success(
        "**Hallazgos clave del Bloque 4:**\n\n"
        "• El fin de semana genera ~8 puntos menos de merma y márgenes ~8 puntos más altos.\n"
        "• Los meses de otoño (sep–oct) concentran la mayor merma del año.\n"
        "• La correlación entre descuento y unidades vendidas es prácticamente nula (r≈0,03).\n"
        "• El markdown debe aplicarse de forma anticipada y selectiva, no reactiva."
    )


# ── Función principal ──────────────────────────────────────────────────────────

def mostrar_bloques(df: "pd.DataFrame", df_global: "pd.DataFrame") -> None:
    st.title("📊 Análisis por Bloques")
    st.markdown("Análisis exploratorio detallado organizado por dimensión temática.")

    tab1, tab2, tab3, tab4 = st.tabs([
        "🧊 Bloque 1: Calidad y Ciclo de Vida",
        "💰 Bloque 2: Rentabilidad Financiera",
        "🚛 Bloque 3: Logística y Operaciones",
        "📅 Bloque 4: Estrategia Comercial",
    ])

    with tab1:
        st.subheader("🧊 Calidad, Temperatura y Caducidad")
        st.markdown(
            "Análisis del ciclo de vida del producto: temperatura de almacenamiento, "
            "sensibilidad al deterioro y gestión de caducidades."
        )
        _b1_charts(df)

    with tab2:
        st.subheader("💰 Rentabilidad Financiera")
        st.markdown(
            "Análisis de márgenes, beneficios y el impacto económico del desperdicio "
            "sobre la cuenta de resultados."
        )
        _b2_charts(df)

    with tab3:
        st.subheader("🚛 Logística y Operaciones")
        st.markdown(
            "Análisis de la cadena de suministro: demanda, distribución, manipulación, "
            "empaque y valoración de proveedores."
        )
        _b3_charts(df)

    with tab4:
        st.subheader("📅 Estrategia Comercial y Tiempo")
        st.markdown(
            "Análisis del efecto del markdown, las promociones y el calendario "
            "sobre la merma y la rentabilidad."
        )
        _b4_charts(df)
