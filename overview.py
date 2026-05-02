import streamlit as st
from streamlit_folium import st_folium
from utils.styles import page_header, score_bar, DISTRICT_COLORS
from utils.data_loader import build_master_table, load_air, load_accidents, load_education, load_hospitals, load_universities
from utils.charts import radar_chart
from utils.maps import make_overview_map


def render():
    page_header("🏙️", "Обзор Алматы", "Ключевые показатели и сравнение районов")

    master = build_master_table()
    air = load_air()
    acc = load_accidents()
    edu = load_education()
    hosp = load_hospitals()
    unis = load_universities()

    # Top metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("🏠 Объявлений о жилье", f"{int(master['listing_count'].sum()):,}")
    with c2:
        st.metric("🌬️ Средний PM2.5", f"{air['pm25_avg'].mean():.1f} мкг/м³")
    with c3:
        st.metric("🚗 Всего ДТП", f"{len(acc):,}")
    with c4:
        total_infra = len(edu) + len(hosp) + len(unis)
        st.metric("🏫 Объектов инфраструктуры", f"{total_infra:,}")

    st.markdown("---")

    # District score cards
    st.subheader("📊 Рейтинг районов")
    rows = [master.iloc[i:i+4] for i in range(0, len(master), 4)]
    for row_data in rows:
        cols = st.columns(4)
        for col, (_, district_row) in zip(cols, row_data.iterrows()):
            color = DISTRICT_COLORS.get(district_row['district_name'], '#3b82f6')
            with col:
                st.markdown(f"""
                <div class="score-card">
                    <h4 style="color:{color}">{district_row['district_name']}</h4>
                </div>
                """, unsafe_allow_html=True)
                score_bar("💰 Доступность", district_row['affordability_score'], '#10b981')
                score_bar("🌬️ Воздух", district_row['air_score'], '#3b82f6')
                score_bar("🛡️ Безопасность", district_row['safety_score'], '#f59e0b')
                score_bar("🏫 Инфраструктура", district_row['infra_score'], '#8b5cf6')
                st.markdown(f"<div class='price-tag'>💰 {district_row['avg_price']/1e6:.1f} млн ₸</div>", unsafe_allow_html=True)

    st.markdown("---")

    # Radar chart
    st.subheader("🔷 Сравнительный радар-чарт")
    st.plotly_chart(radar_chart(master), use_container_width=True)

    st.markdown("---")

    # Map
    st.subheader("🗺️ Карта районов")
    st.caption("Размер круга пропорционален итоговому рейтингу. Кликните на район для деталей.")
    with st.spinner("Загрузка карты..."):
        m = make_overview_map(master)
        st_folium(m, width=None, height=500)
