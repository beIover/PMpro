import streamlit as st
import plotly.graph_objects as go
from utils.styles import page_header, DISTRICT_COLORS
from utils.data_loader import load_accidents
from utils.charts import accident_trend, accident_by_district, accident_sunburst, severity_gauge, feature_importance_chart
from utils.models import train_accident_model, predict_accident_severity


TYPE_LABELS = {1:'Столкновение', 2:'Наезд на пешехода', 3:'Опрокидывание',
               4:'Наезд на препятствие', 5:'Прочие', 6:'Наезд на велосипед',
               7:'Выезд за пределы', 8:'Падение пассажира', 9:'Другое', 10:'Иное'}
LIGHT_LABELS = {1:'Дневной свет', 2:'Сумерки', 3:'Ночь (освещено)', 4:'Ночь (темно)', 0:'Неизвестно'}
WEATHER_LABELS = {1:'Ясно', 2:'Облачно', 3:'Дождь', 4:'Снег', 5:'Туман', 0:'Неизвестно'}
ROAD_LABELS = {1:'Сухое', 2:'Влажное', 3:'Мокрое', 4:'Лёд/снег', 0:'Неизвестно'}
SPEED_LABELS = {0:'Неизвестно', 40:40, 50:50, 60:60, 70:70, 80:80, 90:90, 100:100}
STREET_LABELS = {0:'Нет', 1:'Есть'}
GENDER_LABELS = {0:'Мужской', 1:'Женский'}


def render():
    page_header("🚗", "Безопасность на дорогах", "Анализ ДТП в Алматы 2015–2025")

    acc = load_accidents()

    # Year slider
    min_year = int(acc['year'].min())
    max_year = int(acc['year'].max())
    year_range = st.select_slider(
        "📅 Диапазон лет",
        options=list(range(min_year, max_year + 1)),
        value=(min_year, max_year),
        key="acc_years"
    )
    filtered = acc[(acc['year'] >= year_range[0]) & (acc['year'] <= year_range[1])]

    # Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("🚗 Всего ДТП", f"{len(filtered):,}")
    with c2:
        severe = (filtered['Number_of_Injured'] >= 2).sum()
        st.metric("🆘 Тяжёлых ДТП", f"{severe:,}")
    with c3:
        st.metric("🤕 Среднее пострадавших", f"{filtered['Number_of_Injured'].mean():.2f}")
    with c4:
        by_district = filtered[filtered['district_name'] != 'Прочие']
        worst = by_district.groupby('district_name').size().idxmax() if len(by_district) > 0 else "—"
        st.metric("⚠️ Самый опасный район", worst)

    st.markdown("---")

    # Charts
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(accident_trend(filtered), use_container_width=True)
    with col2:
        st.plotly_chart(accident_by_district(filtered), use_container_width=True)

    # Sunburst
    st.plotly_chart(accident_sunburst(filtered), use_container_width=True)

    # Heatmap hour × day
    st.markdown("---")
    st.subheader("⏰ Тепловая карта: час × день недели")
    hm_data = filtered.groupby(['dayofweek', 'hour']).size().reset_index(name='count')
    hm_pivot = hm_data.pivot(index='dayofweek', columns='hour', values='count').fillna(0)
    days = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
    fig_hm = go.Figure(go.Heatmap(
        z=hm_pivot.values,
        x=[f"{h:02d}:00" for h in hm_pivot.columns],
        y=[days[d] for d in hm_pivot.index],
        colorscale='Reds',
        colorbar=dict(title='ДТП', tickfont=dict(color='#e2e8f0'), titlefont=dict(color='#e2e8f0')),
    ))
    fig_hm.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e2e8f0'), template='plotly_dark',
        height=300, xaxis=dict(color='#e2e8f0'), yaxis=dict(color='#e2e8f0'),
        title=dict(text='Распределение ДТП по часам и дням', font=dict(color='#e2e8f0', size=14)),
    )
    st.plotly_chart(fig_hm, use_container_width=True)

    # ML Severity Predictor
    st.markdown("---")
    st.subheader("🤖 ML-предиктор тяжести ДТП")
    with st.spinner("Обучение модели..."):
        model, encoders, metrics, importance, cat_cols = train_accident_model(acc)

    mc1, mc2, mc3, mc4 = st.columns(4)
    with mc1:
        st.metric("Точность", f"{metrics['accuracy']:.2%}")
    with mc2:
        st.metric("Precision", f"{metrics['precision']:.2%}")
    with mc3:
        st.metric("Recall", f"{metrics['recall']:.2%}")
    with mc4:
        st.metric("F1-Score", f"{metrics['f1']:.2%}")

    with st.expander("🔮 Предсказать тяжесть ДТП", expanded=True):
        fc1, fc2 = st.columns(2)
        with fc1:
            acc_type = st.selectbox("Тип ДТП", list(TYPE_LABELS.keys()), format_func=lambda x: TYPE_LABELS[x])
            lighting = st.selectbox("Освещение", list(LIGHT_LABELS.keys()), format_func=lambda x: LIGHT_LABELS[x])
            weather = st.selectbox("Погода", list(WEATHER_LABELS.keys()), format_func=lambda x: WEATHER_LABELS[x])
            speed = st.selectbox("Ограничение скорости", [0, 40, 50, 60, 70, 80, 90, 100])
        with fc2:
            road = st.selectbox("Покрытие дороги", list(ROAD_LABELS.keys()), format_func=lambda x: ROAD_LABELS[x])
            street_light = st.selectbox("Уличное освещение", [0, 1], format_func=lambda x: STREET_LABELS[x])
            gender = st.selectbox("Пол виновного", [0, 1], format_func=lambda x: GENDER_LABELS[x])

        if st.button("🔮 Оценить риск", type="primary"):
            feature_values = {
                'Accident_Type': acc_type,
                'Lighting_Conditions': lighting,
                'Weather_Conditions': weather,
                'Speed_Limit': speed,
                'Road_Surface_Condition': road,
                'Street_Lighting_Night': street_light,
                'Fault_Person_Gender': gender,
            }
            prob = predict_accident_severity(model, encoders, cat_cols, feature_values)
            st.plotly_chart(severity_gauge(prob), use_container_width=True)
            level = "🟢 Низкий" if prob < 0.33 else "🟡 Средний" if prob < 0.66 else "🔴 Высокий"
            st.markdown(f"**Уровень риска:** {level} ({prob*100:.1f}%)")

    # Feature importance
    st.plotly_chart(feature_importance_chart(importance, "Важность признаков для предсказания тяжести ДТП"),
                    use_container_width=True)
