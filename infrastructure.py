import streamlit as st
import numpy as np
from streamlit_folium import st_folium
from utils.styles import page_header
from utils.data_loader import load_hospitals, load_education, load_universities, DISTRICTS
from utils.charts import infra_bar
from utils.maps import make_infrastructure_map


def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi/2)**2 + np.cos(phi1)*np.cos(phi2)*np.sin(dlambda/2)**2
    return 2*R*np.arcsin(np.sqrt(a))


def render():
    page_header("🗺️", "Инфраструктура", "Больницы, школы, детсады и университеты Алматы")

    hospitals = load_hospitals()
    edu = load_education()
    unis = load_universities()
    schools = edu[edu['Type'] == 'школа']
    kinders = edu[edu['Type'] == 'садик']

    # Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("🏥 Больниц", len(hospitals))
    with c2:
        st.metric("🏫 Школ", len(schools))
    with c3:
        st.metric("🧒 Детсадов", len(kinders))
    with c4:
        st.metric("🎓 Университетов", len(unis))

    st.markdown("---")

    # Layer toggles
    st.subheader("🔧 Слои карты")
    col1, col2, col3, col4 = st.columns(4)
    show_hosp = col1.checkbox("🏥 Больницы", value=True)
    show_school = col2.checkbox("🏫 Школы", value=True)
    show_kinder = col3.checkbox("🧒 Детсады", value=False)
    show_uni = col4.checkbox("🎓 Университеты", value=True)

    with st.spinner("Загрузка карты..."):
        m = make_infrastructure_map(hospitals, edu, unis, show_hosp, show_school, show_kinder, show_uni)
        st_folium(m, width=None, height=520)

    st.markdown("---")

    # Bar chart by district
    st.subheader("📊 Объекты образования по районам")
    st.plotly_chart(infra_bar(edu, hospitals, unis), use_container_width=True)

    # Distance analysis
    st.markdown("---")
    st.subheader("📍 Анализ доступности")
    st.caption("Выберите район для оценки ближайшей инфраструктуры")

    selected_district = st.selectbox("Выберите район", DISTRICTS, key="infra_dist")
    from utils.data_loader import DISTRICT_COORDS
    district_coords = DISTRICT_COORDS.get(selected_district, [43.24, 76.93])
    lat0, lon0 = district_coords

    if st.button("🔍 Найти ближайшую инфраструктуру", type="primary"):
        col_h, col_s, col_u = st.columns(3)

        with col_h:
            st.markdown("### 🏥 Ближайшие больницы")
            hosp_valid = hospitals.dropna(subset=['lat', 'lon'])
            hosp_valid = hosp_valid.copy()
            hosp_valid['dist'] = hosp_valid.apply(
                lambda r: haversine(lat0, lon0, r['lat'], r['lon']), axis=1)
            top_hosp = hosp_valid.nsmallest(3, 'dist')
            for _, r in top_hosp.iterrows():
                st.markdown(f"""
                <div style="background:#111827;border:1px solid #1e3a5f;border-radius:8px;padding:10px;margin-bottom:8px">
                    <b style="color:#ef4444">🏥 {r['Name']}</b><br>
                    <span style="color:#64748b">{r['Address']}</span><br>
                    <span style="color:#10b981">📏 {r['dist']:.1f} км</span>
                </div>
                """, unsafe_allow_html=True)

        with col_s:
            st.markdown("### 🏫 Ближайшие школы")
            sch_valid = schools.dropna(subset=['lat', 'lon']).copy()
            sch_valid['dist'] = sch_valid.apply(
                lambda r: haversine(lat0, lon0, r['lat'], r['lon']), axis=1)
            top_sch = sch_valid.nsmallest(5, 'dist')
            for _, r in top_sch.iterrows():
                st.markdown(f"""
                <div style="background:#111827;border:1px solid #1e3a5f;border-radius:8px;padding:10px;margin-bottom:8px">
                    <b style="color:#3b82f6">🏫 {r['Name'][:40]}</b><br>
                    <span style="color:#64748b">{r.get('District','')}</span><br>
                    <span style="color:#10b981">📏 {r['dist']:.1f} км</span>
                </div>
                """, unsafe_allow_html=True)

        with col_u:
            st.markdown("### 🎓 Ближайшие ВУЗы")
            uni_valid = unis.dropna(subset=['lat', 'lon']).copy()
            uni_valid['dist'] = uni_valid.apply(
                lambda r: haversine(lat0, lon0, r['lat'], r['lon']), axis=1)
            top_uni = uni_valid.nsmallest(3, 'dist')
            for _, r in top_uni.iterrows():
                st.markdown(f"""
                <div style="background:#111827;border:1px solid #1e3a5f;border-radius:8px;padding:10px;margin-bottom:8px">
                    <b style="color:#8b5cf6">🎓 {r['Name'][:40]}</b><br>
                    <span style="color:#64748b">{r['Address'][:50]}</span><br>
                    <span style="color:#10b981">📏 {r['dist']:.1f} км</span>
                </div>
                """, unsafe_allow_html=True)
