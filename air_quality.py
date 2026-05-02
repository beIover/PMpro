import streamlit as st
from streamlit_folium import st_folium
import plotly.express as px
from utils.styles import page_header, DISTRICT_COLORS
from utils.data_loader import load_air, DISTRICTS
from utils.charts import air_timeseries, air_grouped_bar
from utils.maps import make_air_heatmap


AQI_TABLE = [
    ("0–5", "Хорошее", "#10b981", "Безопасно для всех"),
    ("5–15", "Умеренное", "#f59e0b", "Допустимо для большинства"),
    ("15–25", "Нездоровое для чувствительных", "#f97316", "Осторожно для детей и пожилых"),
    ("25–50", "Нездоровое", "#ef4444", "Все должны ограничить пребывание на улице"),
    ("50+", "Опасное", "#7c3aed", "Избегать любой активности на улице"),
]


def render():
    page_header("🌬️", "Качество воздуха", "Мониторинг PM2.5 и PM10 по районам Алматы")

    air = load_air()

    # Sidebar filters
    with st.sidebar:
        st.markdown("### 🔍 Фильтры")
        selected_districts = st.multiselect(
            "Районы", DISTRICTS, default=DISTRICTS, key="air_districts")
        date_range = st.date_input(
            "Диапазон дат",
            value=(air['date'].min().date(), air['date'].max().date()),
            min_value=air['date'].min().date(),
            max_value=air['date'].max().date(),
            key="air_dates"
        )

    if not selected_districts:
        st.warning("Выберите хотя бы один район")
        return

    # Filter data
    filtered = air[air['district'].isin(selected_districts)]
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        import pandas as pd
        filtered = filtered[
            (filtered['date'].dt.date >= date_range[0]) &
            (filtered['date'].dt.date <= date_range[1])
        ]

    # Metrics row
    c1, c2, c3, c4 = st.columns(4)
    avg25 = filtered['pm25_avg'].mean()
    avg10 = filtered['pm10_avg'].mean()
    max25 = filtered['pm25_avg'].max()
    with c1:
        st.metric("Средний PM2.5", f"{avg25:.1f} мкг/м³")
    with c2:
        st.metric("Средний PM10", f"{avg10:.1f} мкг/м³")
    with c3:
        st.metric("Макс. PM2.5", f"{max25:.1f} мкг/м³")
    with c4:
        who_limit = 5.0
        excess = avg25 / who_limit
        st.metric("Превышение ПДК (ВОЗ)", f"×{excess:.1f}", delta=f"{avg25 - who_limit:+.1f}", delta_color="inverse")

    # Line chart
    st.markdown("---")
    st.plotly_chart(air_timeseries(filtered, selected_districts), use_container_width=True)

    # Grouped bar
    st.plotly_chart(air_grouped_bar(filtered, selected_districts), use_container_width=True)

    # Animated scatter
    st.markdown("---")
    st.subheader("🔵 Анимированный пузырьковый график")
    monthly = filtered.groupby(['district', 'month']).agg(
        pm25=('pm25_avg', 'mean'),
        pm10=('pm10_avg', 'mean'),
        stations=('stations_count', 'mean'),
    ).reset_index()
    month_names = {1:'Янв',2:'Фев',3:'Мар',4:'Апр',5:'Май',6:'Июн',
                   7:'Июл',8:'Авг',9:'Сен',10:'Окт',11:'Ноя',12:'Дек'}
    monthly['month_name'] = monthly['month'].map(month_names)
    fig = px.scatter(
        monthly, x='pm25', y='pm10', size='stations',
        color='district', color_discrete_map=DISTRICT_COLORS,
        animation_frame='month_name', animation_group='district',
        text='district',
        labels={'pm25':'PM2.5 мкг/м³', 'pm10':'PM10 мкг/м³'},
        size_max=40,
        template='plotly_dark',
    )
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      font=dict(color='#e2e8f0'), height=450,
                      xaxis=dict(gridcolor='#1e3a5f'), yaxis=dict(gridcolor='#1e3a5f'))
    st.plotly_chart(fig, use_container_width=True)

    # Heatmap
    st.markdown("---")
    st.subheader("🗺️ Тепловая карта PM2.5")
    with st.spinner("Загрузка тепловой карты..."):
        m = make_air_heatmap(filtered)
        st_folium(m, width=None, height=450)

    # AQI table
    st.markdown("---")
    st.subheader("📋 Интерпретация индекса качества воздуха")
    for pm_range, status, color, advice in AQI_TABLE:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:16px;padding:10px;
                    background:#111827;border-radius:8px;margin-bottom:8px;
                    border-left:4px solid {color}">
            <span style="font-weight:700;color:{color};min-width:80px">PM2.5: {pm_range}</span>
            <span class="pill" style="background:{color}26;color:{color};min-width:200px">{status}</span>
            <span style="color:#64748b">{advice}</span>
        </div>
        """, unsafe_allow_html=True)
