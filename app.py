import streamlit as st

# Page config MUST be first Streamlit call
st.set_page_config(
    page_title="Smart District Analytics — Almaty",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

from utils.styles import inject_css

inject_css()

# Sidebar navigation
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:16px 0 8px">
        <div style="font-size:2.5rem">🏙️</div>
        <div style="font-weight:700;font-size:1.1rem;color:#e2e8f0">Smart District Analytics</div>
        <div style="color:#64748b;font-size:0.8rem">Алматы</div>
    </div>
    <hr style="border-color:#1e3a5f;margin:12px 0">
    """, unsafe_allow_html=True)

    page = st.radio(
        "Навигация",
        [
            "🏙️ Дашборд",
            "🏆 Рейтинг",
            "🌬️ Качество воздуха",
            "🚗 Безопасность",
            "🏠 Недвижимость",
            "🗺️ Инфраструктура",
            "🤖 ML & Прогнозы",
        ],
        label_visibility="collapsed",
    )

    st.markdown("""
    <hr style="border-color:#1e3a5f;margin:12px 0">
    <div style="color:#64748b;font-size:0.75rem;text-align:center">
        Данные: Алматы 2015–2026<br>
        Powered by Streamlit + Plotly
    </div>
    """, unsafe_allow_html=True)

# Route to pages
with st.spinner("Загрузка данных..."):
    if page == "🏙️ Дашборд":
        from pages.overview import render
    elif page == "🏆 Рейтинг":
        from pages.ranking import render
    elif page == "🌬️ Качество воздуха":
        from pages.air_quality import render
    elif page == "🚗 Безопасность":
        from pages.accidents import render
    elif page == "🏠 Недвижимость":
        from pages.housing import render
    elif page == "🗺️ Инфраструктура":
        from pages.infrastructure import render
    elif page == "🤖 ML & Прогнозы":
        from pages.ml_models import render

render()
