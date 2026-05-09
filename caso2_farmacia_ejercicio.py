import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# ── Configuración de página ────────────────────────────────────
st.set_page_config(
    page_title="FarmaData Analytics",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Estilos CSS ────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

  html, body, [class*="css"] {
      font-family: 'DM Sans', sans-serif;
  }
  h1, h2, h3 {
      font-family: 'Syne', sans-serif !important;
  }

  /* Sidebar */
  [data-testid="stSidebar"] {
      background: linear-gradient(180deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
  }
  [data-testid="stSidebar"] * {
      color: #e0f0ff !important;
  }
  [data-testid="stSidebar"] .stMultiSelect label,
  [data-testid="stSidebar"] .stSelectbox label,
  [data-testid="stSidebar"] .stCheckbox label {
      color: #a8d8ea !important;
      font-size: 0.85rem;
      letter-spacing: 0.05em;
      text-transform: uppercase;
  }

  /* KPI Cards */
  .kpi-card {
      background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
      border: 1px solid rgba(0,200,200,0.2);
      border-radius: 12px;
      padding: 0.7rem 1rem;
      text-align: center;
      box-shadow: 0 4px 24px rgba(0,200,200,0.08);
      transition: transform 0.2s;
  }
  .kpi-card:hover { transform: translateY(-3px); }
  .kpi-value {
      font-family: 'Syne', sans-serif;
      font-size: 1.2rem;
      font-weight: 800;
      color: #00d4cc;
      line-height: 1.1;
  }
  .kpi-label {
      font-size: 0.68rem;
      color: #8899bb;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      margin-top: 0.2rem;
  }
  .kpi-icon { font-size: 1rem; margin-bottom: 0.2rem; }

  /* Alert */
  .alerta-critica {
      background: linear-gradient(135deg, #3d0000, #1a0000);
      border: 1px solid #ff4444;
      border-radius: 12px;
      padding: 1rem 1.4rem;
      color: #ffaaaa;
      font-size: 0.9rem;
  }

  /* Section headers */
  .section-title {
      font-family: 'Syne', sans-serif;
      font-size: 1.05rem;
      font-weight: 700;
      color: #00d4cc;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      border-left: 3px solid #00d4cc;
      padding-left: 0.7rem;
      margin-bottom: 0.8rem;
  }

  /* Main background */
  .main { background-color: #0a0e1a; }
  [data-testid="stAppViewContainer"] {
      background: #0a0e1a;
  }
  [data-testid="stHeader"] { background: transparent; }

  /* Divider */
  hr { border-color: rgba(0,200,200,0.15); }
</style>
""", unsafe_allow_html=True)

# ── Carga de datos ─────────────────────────────────────────────
@st.cache_data
def cargar_datos():
    df = pd.read_csv('caso2_farmacia_dataset.csv')
    df['fecha_venta'] = pd.to_datetime(df['fecha_venta'])
    return df

try:
    df = cargar_datos()
except FileNotFoundError:
    st.error("⚠️ No se encontró 'caso2_farmacia_dataset.csv'. Asegúrate de que esté en el mismo directorio.")
    st.stop()

# ── SIDEBAR ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💊 FarmaData")
    st.markdown("**Analytics Dashboard**")
    st.divider()

    st.markdown("### 🔍 Filtros")

    ciudades = st.multiselect(
        "Ciudad",
        options=sorted(df['ciudad'].unique()),
        default=sorted(df['ciudad'].unique())
    )

    categorias = st.multiselect(
        "Categoría",
        options=sorted(df['categoria'].unique()),
        default=sorted(df['categoria'].unique())
    )

    regimen = st.multiselect(
        "Régimen",
        options=sorted(df['regimen'].unique()),
        default=sorted(df['regimen'].unique())
    )

    st.divider()
    solo_stock_critico = st.checkbox("⚠️ Solo stock crítico (<90 días vencimiento, <50 unidades)")

    st.divider()
    st.caption("FarmaPlus · 5 ciudades colombianas")

# ── Filtrar datos ──────────────────────────────────────────────
df_f = df[
    df['ciudad'].isin(ciudades) &
    df['categoria'].isin(categorias) &
    df['regimen'].isin(regimen)
]

if solo_stock_critico:
    df_f = df_f[(df_f['dias_vencimiento'] < 90) & (df_f['stock_disponible'] < 50)]

# ── HEADER ─────────────────────────────────────────────────────
st.markdown("# 💊 FarmaData Analytics")
st.markdown(f"**FarmaPlus** · `{len(df_f):,}` registros filtrados de `{len(df):,}` totales")
st.divider()

# ── KPIs ───────────────────────────────────────────────────────
total_ventas   = df_f['total_venta_cop'].sum()
promedio_venta = df_f['total_venta_cop'].mean() if len(df_f) else 0
total_unidades = df_f['cantidad_unidades'].sum()
num_farmacias  = df_f['farmacia'].nunique() if 'farmacia' in df_f.columns else 0
stock_critico_count = len(df_f[(df_f['dias_vencimiento'] < 90) & (df_f['stock_disponible'] < 50)])

c1, c2, c3, c4, c5 = st.columns(5)
kpis = [
    (c1, "💰", f"${total_ventas/1e6:.1f}M", "Ventas Totales COP"),
    (c2, "📊", f"${promedio_venta:,.0f}", "Venta Promedio"),
    (c3, "📦", f"{total_unidades:,}", "Unidades Vendidas"),
    (c4, "🏥", str(num_farmacias), "Farmacias Activas"),
    (c5, "⚠️", str(stock_critico_count), "Stock Crítico"),
]
for col, icon, val, label in kpis:
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">{icon}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-label">{label}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── FILA 1: Top 5 medicamentos + Pie categorías ────────────────
col_a, col_b = st.columns([3, 2])

with col_a:
    st.markdown('<div class="section-title">🏆 Top 5 Medicamentos por Ventas</div>', unsafe_allow_html=True)
    top5 = (
        df_f.groupby('medicamento')
            .agg(ventas_totales=('total_venta_cop', 'sum'),
                 unidades=('cantidad_unidades', 'sum'))
            .sort_values('ventas_totales', ascending=False)
            .head(5)
            .reset_index()
    )
    fig1 = px.bar(
        top5, x='ventas_totales', y='medicamento', orientation='h',
        color='ventas_totales', color_continuous_scale='Teal',
        text_auto='.2s',
        labels={'ventas_totales': 'Ventas (COP)', 'medicamento': ''}
    )
    fig1.update_layout(
        template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)', showlegend=False,
        coloraxis_showscale=False, height=320,
        yaxis={'categoryorder': 'total ascending'},
        margin=dict(l=0, r=10, t=10, b=30)
    )
    st.plotly_chart(fig1, use_container_width=True)

with col_b:
    st.markdown('<div class="section-title">💊 Ventas por Categoría</div>', unsafe_allow_html=True)
    ventas_cat = df_f.groupby('categoria')['total_venta_cop'].sum().reset_index()
    fig2 = px.pie(
        ventas_cat, names='categoria', values='total_venta_cop',
        color_discrete_sequence=px.colors.qualitative.Pastel,
        hole=0.45
    )
    fig2.update_layout(
        template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
        height=320, margin=dict(l=0, r=0, t=10, b=10),
        legend=dict(font=dict(size=11))
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── FILA 2: Serie de tiempo ────────────────────────────────────
st.markdown('<div class="section-title">📅 Evolución Mensual de Ventas</div>', unsafe_allow_html=True)
ventas_mes = (
    df_f.groupby(df_f['fecha_venta'].dt.to_period('M'))['total_venta_cop']
        .sum().reset_index()
)
ventas_mes['fecha_venta'] = ventas_mes['fecha_venta'].astype(str)
fig3 = px.line(
    ventas_mes, x='fecha_venta', y='total_venta_cop', markers=True,
    labels={'fecha_venta': 'Mes', 'total_venta_cop': 'Ventas (COP)'}
)
fig3.update_traces(line_color='#00d4cc', line_width=2.5, marker_size=6)
fig3.update_layout(
    template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)', height=280,
    margin=dict(l=0, r=0, t=10, b=40)
)
st.plotly_chart(fig3, use_container_width=True)

# ── FILA 3: Scatter + Heatmap ──────────────────────────────────
col_c, col_d = st.columns(2)

with col_c:
    st.markdown('<div class="section-title">💰 Precio vs Cantidad Vendida</div>', unsafe_allow_html=True)
    fig4 = px.scatter(
        df_f, x='precio_unitario_cop', y='cantidad_unidades',
        color='categoria', hover_data=['medicamento', 'farmacia'],
        labels={'precio_unitario_cop': 'Precio Unitario (COP)', 'cantidad_unidades': 'Unidades'},
        opacity=0.7
    )
    fig4.update_layout(
        template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)', height=340,
        margin=dict(l=0, r=0, t=10, b=40),
        legend=dict(title='', font=dict(size=10))
    )
    st.plotly_chart(fig4, use_container_width=True)

with col_d:
    st.markdown('<div class="section-title">🌡️ Ventas por Ciudad y Trimestre</div>', unsafe_allow_html=True)
    if len(df_f) > 0:
        pivot = df_f.pivot_table(
            values='total_venta_cop', index='ciudad',
            columns='trimestre', aggfunc='sum'
        ).round(0)
        fig5 = px.imshow(
            pivot, color_continuous_scale='Teal', text_auto='.2s',
            labels={'color': 'COP'}
        )
        fig5.update_layout(
            template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
            height=340, margin=dict(l=0, r=0, t=10, b=40)
        )
        st.plotly_chart(fig5, use_container_width=True)
    else:
        st.info("Sin datos para mostrar.")

# ── TABLA: Stock crítico ───────────────────────────────────────
st.divider()
st.markdown('<div class="section-title">⚠️ Stock Crítico — Vencimiento &lt;90 días y Stock &lt;50 unidades</div>', unsafe_allow_html=True)

stock_critico_df = df_f[
    (df_f['dias_vencimiento'] < 90) &
    (df_f['stock_disponible'] < 50)
][['medicamento', 'farmacia', 'ciudad', 'stock_disponible', 'dias_vencimiento']]\
  .sort_values('dias_vencimiento')\
  .drop_duplicates()\
  .reset_index(drop=True)

if len(stock_critico_df) > 0:
    st.markdown(f'<div class="alerta-critica">⚠️ Se encontraron <strong>{len(stock_critico_df)}</strong> productos en estado crítico.</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    st.dataframe(
        stock_critico_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "dias_vencimiento": st.column_config.ProgressColumn(
                "Días p/ vencimiento", min_value=0, max_value=90, format="%d días"
            ),
            "stock_disponible": st.column_config.NumberColumn("Stock disponible", format="%d 📦")
        }
    )
else:
    st.success("✅ No hay productos en estado crítico con los filtros actuales.")

st.divider()
st.caption("FarmaData Analytics · FarmaPlus Colombia · Desarrollado con Streamlit + Plotly")