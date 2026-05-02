import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from utils.styles import page_header, DISTRICT_COLORS
from utils.data_loader import load_housing, load_accidents, build_master_table, DISTRICTS
from utils.models import (train_price_model, predict_price,
                          train_accident_model, predict_accident_severity,
                          train_clustering)
from utils.charts import (feature_importance_chart, severity_gauge,
                          cluster_scatter)


def render():
    page_header("🤖", "ML & Прогнозы", "Машинное обучение для анализа рынка жилья и безопасности")

    housing = load_housing()
    accidents = load_accidents()
    master = build_master_table()

    # Model cards overview
    st.subheader("📦 Обучение моделей")
    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        st.markdown("""
        <div style="background:#111827;border:1px solid #3b82f6;border-radius:12px;padding:20px">
            <div style="font-size:2rem">🏠</div>
            <h4 style="color:#3b82f6;margin:8px 0">Предиктор цены жилья</h4>
            <p style="color:#64748b;font-size:0.85rem">Random Forest Regressor<br>
            Признаки: район, комнаты, площадь, этаж</p>
        </div>""", unsafe_allow_html=True)
    with mc2:
        st.markdown("""
        <div style="background:#111827;border:1px solid #ef4444;border-radius:12px;padding:20px">
            <div style="font-size:2rem">🚗</div>
            <h4 style="color:#ef4444;margin:8px 0">Классификатор тяжести ДТП</h4>
            <p style="color:#64748b;font-size:0.85rem">Random Forest Classifier<br>
            Признаки: тип, погода, скорость, покрытие</p>
        </div>""", unsafe_allow_html=True)
    with mc3:
        st.markdown("""
        <div style="background:#111827;border:1px solid #10b981;border-radius:12px;padding:20px">
            <div style="font-size:2rem">🗂️</div>
            <h4 style="color:#10b981;margin:8px 0">Кластеризация районов</h4>
            <p style="color:#64748b;font-size:0.85rem">KMeans (k=3)<br>
            Признаки: доступность, воздух, безопасность, инфра</p>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # Model 1: Price predictor
    st.subheader("🏠 Модель 1: Предиктор стоимости жилья")
    with st.spinner("Обучение модели цен..."):
        p_model, p_le, p_metrics, p_importance = train_price_model(housing)

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.metric("R² Score", f"{p_metrics['r2']:.4f}")
    with col_m2:
        st.metric("MAE", f"{p_metrics['mae']/1e6:.3f} млн ₸")

    st.plotly_chart(feature_importance_chart(p_importance, "Важность признаков: цена жилья"),
                    use_container_width=True)

    st.subheader("🔮 Предсказание цены")
    pc1, pc2 = st.columns(2)
    with pc1:
        pp_dist = st.selectbox("Район", DISTRICTS, key="ml_dist")
        pp_rooms = st.slider("Комнаты", 1, 6, 2, key="ml_rooms")
        pp_area = st.slider("Площадь (м²)", 20, 300, 80, key="ml_area")
    with pc2:
        pp_floor = st.slider("Этаж", 1, 30, 7, key="ml_floor")
        pp_total = st.slider("Этажей в доме", 1, 30, 16, key="ml_total")

    if st.button("💰 Рассчитать стоимость", type="primary", key="ml_calc"):
        pred, std = predict_price(p_model, p_le, pp_dist, pp_rooms, pp_area, pp_floor, pp_total)
        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            st.metric("Прогноз", f"{pred/1e6:.2f} млн ₸")
        with col_r2:
            st.metric("Нижняя граница", f"{(pred-std)/1e6:.2f} млн ₸")
        with col_r3:
            st.metric("Верхняя граница", f"{(pred+std)/1e6:.2f} млн ₸")
        # Gauge
        max_price = housing['price_num'].max()
        pct = min(pred / max_price, 1.0)
        fig_gauge = go.Figure(go.Indicator(
            mode='gauge+number',
            value=pred / 1e6,
            number=dict(suffix=' млн ₸', font=dict(color='#e2e8f0', size=32)),
            gauge=dict(
                axis=dict(range=[0, max_price/1e6], tickcolor='#64748b'),
                bar=dict(color='#3b82f6'),
                bgcolor='rgba(0,0,0,0)',
                steps=[
                    dict(range=[0, max_price/1e6*0.33], color='rgba(16,185,129,0.15)'),
                    dict(range=[max_price/1e6*0.33, max_price/1e6*0.66], color='rgba(245,158,11,0.15)'),
                    dict(range=[max_price/1e6*0.66, max_price/1e6], color='rgba(239,68,68,0.15)'),
                ],
            ),
            title=dict(text='Прогнозируемая стоимость', font=dict(color='#e2e8f0')),
        ))
        fig_gauge.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#e2e8f0'),
            height=280, margin=dict(l=30, r=30, t=60, b=20))
        st.plotly_chart(fig_gauge, use_container_width=True)

    st.markdown("---")

    # Model 2: Accident severity
    st.subheader("🚗 Модель 2: Классификатор тяжести ДТП")
    with st.spinner("Обучение классификатора ДТП..."):
        a_model, a_enc, a_metrics, a_imp, a_cols = train_accident_model(accidents)

    col_a1, col_a2, col_a3, col_a4 = st.columns(4)
    with col_a1:
        st.metric("Accuracy", f"{a_metrics['accuracy']:.2%}")
    with col_a2:
        st.metric("Precision", f"{a_metrics['precision']:.2%}")
    with col_a3:
        st.metric("Recall", f"{a_metrics['recall']:.2%}")
    with col_a4:
        st.metric("F1", f"{a_metrics['f1']:.2%}")

    st.plotly_chart(feature_importance_chart(a_imp, "Важность признаков: тяжесть ДТП"),
                    use_container_width=True)

    st.markdown("---")

    # Model 3: Clustering
    st.subheader("🗂️ Модель 3: Кластеризация районов (KMeans k=3)")
    with st.spinner("Кластеризация..."):
        km, cluster_names, features = train_clustering(master)

    cluster_colors = {'Премиум': '#10b981', 'Сбалансированный': '#f59e0b', 'Доступный': '#ef4444'}
    master_c = master.copy()
    master_c['cluster'] = cluster_names
    for cl in ['Премиум', 'Сбалансированный', 'Доступный']:
        districts_in = master_c[master_c['cluster'] == cl]['district_name'].tolist()
        color = cluster_colors.get(cl, '#3b82f6')
        st.markdown(f"""
        <div style="background:#111827;border:1px solid {color};border-radius:8px;padding:12px;margin-bottom:8px">
            <b style="color:{color}">{cl}:</b>
            {'  '.join(f'<span class="pill" style="background:{color}26;color:{color}">{d}</span>' for d in districts_in)}
        </div>
        """, unsafe_allow_html=True)

    st.plotly_chart(cluster_scatter(master_c, cluster_names), use_container_width=True)

    # Cluster profile heatmap
    import plotly.graph_objects as go
    cluster_profile = master_c.groupby('cluster')[features].mean()
    feat_labels = {'affordability_score': 'Доступность', 'air_score': 'Воздух',
                   'safety_score': 'Безопасность', 'infra_score': 'Инфраструктура'}
    fig_cp = go.Figure(go.Heatmap(
        z=cluster_profile.values,
        x=[feat_labels.get(f, f) for f in features],
        y=cluster_profile.index.tolist(),
        colorscale='Blues',
        text=cluster_profile.values.round(1),
        texttemplate="%{text}",
        colorbar=dict(tickfont=dict(color='#e2e8f0'), titlefont=dict(color='#e2e8f0')),
    ))
    fig_cp.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e2e8f0'), template='plotly_dark',
        height=300, xaxis=dict(color='#e2e8f0'), yaxis=dict(color='#e2e8f0'),
        title=dict(text='Профиль кластеров', font=dict(color='#e2e8f0', size=14)),
    )
    st.plotly_chart(fig_cp, use_container_width=True)
