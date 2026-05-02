import streamlit as st
from streamlit_folium import st_folium
from utils.styles import page_header, DISTRICT_COLORS
from utils.data_loader import load_housing, DISTRICTS
from utils.charts import housing_boxplot, housing_scatter, housing_heatmap, feature_importance_chart
from utils.maps import make_housing_map
from utils.models import train_price_model, predict_price


def render():
    page_header("🏠", "Недвижимость", "Анализ цен на жильё в Алматы")

    housing = load_housing()

    # Sidebar filters
    with st.sidebar:
        st.markdown("### 🔍 Фильтры")
        sel_districts = st.multiselect("Районы", DISTRICTS, default=DISTRICTS, key="hs_dist")
        sel_rooms = st.multiselect("Комнаты", [1, 2, 3, 4, 5], default=[1, 2, 3, 4, 5], key="hs_rooms")
        price_range = st.slider(
            "Цена (млн ₸)", 0.0, 300.0, (0.0, 300.0), step=5.0, key="hs_price")
        area_range = st.slider(
            "Площадь (м²)", 10, 300, (10, 300), key="hs_area")

    # Filter
    df = housing[housing['district'].isin(sel_districts)]
    df = df[df['rooms'].isin(sel_rooms)]
    df = df[(df['price_num'] / 1e6 >= price_range[0]) & (df['price_num'] / 1e6 <= price_range[1])]
    df = df[(df['area'] >= area_range[0]) & (df['area'] <= area_range[1])]

    # Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("🏠 Объявлений", f"{len(df):,}")
    with c2:
        st.metric("💰 Средняя цена", f"{df['price_num'].mean()/1e6:.1f} млн ₸")
    with c3:
        st.metric("📐 Средняя площадь", f"{df['area'].mean():.0f} м²")
    with c4:
        st.metric("💸 Цена за м²", f"{df['price_per_sqm'].mean()/1000:.0f} тыс. ₸")

    st.markdown("---")

    # Charts
    st.plotly_chart(housing_boxplot(df), use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(housing_scatter(df), use_container_width=True)
    with col2:
        st.plotly_chart(housing_heatmap(df), use_container_width=True)

    # Map
    st.markdown("---")
    st.subheader("🗺️ Карта объявлений (выборка 300)")
    with st.spinner("Загрузка карты..."):
        m = make_housing_map(df)
        st_folium(m, width=None, height=480)

    # Data table
    st.markdown("---")
    st.subheader("📋 Таблица объявлений")
    display_cols = ['Title', 'district', 'rooms', 'area', 'floor', 'total_floors', 'price_num', 'price_per_sqm', 'Link']
    st.dataframe(
        df[display_cols].rename(columns={
            'Title': 'Название', 'district': 'Район', 'rooms': 'Комн.',
            'area': 'Площадь', 'floor': 'Этаж', 'total_floors': 'Этажей',
            'price_num': 'Цена (₸)', 'price_per_sqm': '₸/м²', 'Link': 'Ссылка'
        }),
        column_config={
            'Цена (₸)': st.column_config.NumberColumn(format="%.0f ₸"),
            '₸/м²': st.column_config.NumberColumn(format="%.0f ₸"),
            'Ссылка': st.column_config.LinkColumn(),
        },
        use_container_width=True,
        height=300,
    )

    # Price predictor
    st.markdown("---")
    st.subheader("🤖 ML-предиктор цены")
    with st.spinner("Обучение модели..."):
        model, le, metrics, importance = train_price_model(housing)

    mc1, mc2 = st.columns(2)
    with mc1:
        st.metric("R² Score", f"{metrics['r2']:.3f}")
    with mc2:
        st.metric("MAE", f"{metrics['mae']/1e6:.2f} млн ₸")

    with st.expander("🔮 Предсказать стоимость квартиры", expanded=True):
        pc1, pc2 = st.columns(2)
        with pc1:
            p_district = st.selectbox("Район", DISTRICTS, key="pred_dist")
            p_rooms = st.slider("Количество комнат", 1, 6, 2, key="pred_rooms")
            p_area = st.slider("Площадь (м²)", 20, 300, 60, key="pred_area")
        with pc2:
            p_floor = st.slider("Этаж", 1, 30, 5, key="pred_floor")
            p_total = st.slider("Всего этажей", 1, 30, 12, key="pred_total")

        if st.button("💰 Рассчитать стоимость", type="primary"):
            pred, std = predict_price(model, le, p_district, p_rooms, p_area, p_floor, p_total)
            st.success(f"💰 Прогнозируемая цена: **{pred/1e6:.2f} млн ₸**")
            st.info(f"📊 Диапазон ±1σ: {(pred-std)/1e6:.2f} – {(pred+std)/1e6:.2f} млн ₸")

    st.plotly_chart(feature_importance_chart(importance, "Важность признаков для цены"),
                    use_container_width=True)
