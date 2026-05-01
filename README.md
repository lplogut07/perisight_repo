# PeriSight — Plataforma de Análisis de Inventario Perecedero

## Instalación

```bash
pip install -r requirements.txt
```

## Preparar el dataset

Coloca el archivo `perishable_goods_management.csv` en la carpeta `data/`:

```
perisight/
└── data/
    └── perishable_goods_management.csv
```

La app también busca el CSV en `../perishable_goods_management.csv` (directorio padre), por lo que si ejecutas desde la carpeta `perisight/` y el CSV está en el directorio raíz del proyecto, funcionará automáticamente.

## Ejecución

```bash
cd perisight
streamlit run app.py
```

## Módulos

| Módulo | Descripción |
|---|---|
| 🏠 Dashboard Global | KPIs ejecutivos: margen, tasa deterioro, ingresos, alertas |
| 📊 Análisis por Bloques | AED detallado en 4 dimensiones: calidad, rentabilidad, logística, estrategia comercial |
| 🔗 Análisis Interbloque | Matrices de correlación, 17 gráficos bivariantes cruzados e inferencia estadística |
| 🚨 Alertas y Recomendaciones | Semáforo de riesgo con recomendaciones automáticas por producto |
| 📈 Estimaciones | Stock sugerido, merma proyectada y simulador de impacto del markdown |

## Filtros globales

El panel lateral permite filtrar por **región** y **categoría de producto**. Todos los módulos se actualizan automáticamente con los filtros aplicados.

## Cargar dataset propio

Usa el botón **"Cargar tu propio dataset"** en el panel lateral para subir un CSV con la misma estructura que el dataset original.
