import streamlit as st
import pandas as pd
from utils.styles import page_header, DISTRICT_COLORS
from utils.data_loader import build_master_table
from utils.charts import composite_bar


PRESETS = {
    "🏠 Семья с детьми": dict(w_afford=20, w_air=20, w_safe=30, w_infra=30),
    "💼 Молодой профессионал": dict(w_afford=35, w_air=25, w_safe=20, w_infra=20),
    "📈 Инвестор": dict(w_afford=40, w_air=15, w_safe=25, w_infra=20),
    "⚖️ Равный вес": dict(w_afford=25, w_air=25, w_safe=25, w_infra=25),
}


def render():
    page_header("🏆", "Рейтинг районов", "Настройте веса критериев и найдите идеальный район")

    master = build_master_table()

    # Preset buttons
    st.subheader("🎯 Что важнее всего для вас?")
    preset_cols = st.columns(len(PRESETS))
    preset_key = st.session_state.get('preset_name', None)
    for col, (name, weights) in zip(preset_cols, PRESETS.items()):
        with col:
            if st.button(name, use_container_width=True):
                st.session_state['preset_name'] = name
                st.session_state.update(weights)

    st.markdown("---")

    # Weight sliders
    st.subheader("⚖️ Настройка весов")
    defaults = PRESETS.get(st.session_state.get('preset_name', ''), PRESETS["⚖️ Равный вес"])
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        w_afford = st.slider("💰 Доступность", 0, 100, st.session_state.get('w_afford', defaults['w_afford']))
    with c2:
        w_air = st.slider("🌬️ Воздух", 0, 100, st.session_state.get('w_air', defaults['w_air']))
    with c3:
        w_safe = st.slider("🛡️ Безопасность", 0, 100, st.session_state.get('w_safe', defaults['w_safe']))
    with c4:
        w_infra = st.slider("🏫 Инфраструктура", 0, 100, st.session_state.get('w_infra', defaults['w_infra']))

    total = w_afford + w_air + w_safe + w_infra
    if total == 0:
        total = 1
    nw = dict(afford=w_afford/total, air=w_air/total, safe=w_safe/total, infra=w_infra/total)

    st.info(f"🔄 Нормализованные веса: Доступность **{nw['afford']*100:.0f}%** | Воздух **{nw['air']*100:.0f}%** | Безопасность **{nw['safe']*100:.0f}%** | Инфраструктура **{nw['infra']*100:.0f}%**")

    # Compute scores
    df = master.copy()
    df['weighted_score'] = (
        df['affordability_score'] * nw['afford'] +
        df['air_score'] * nw['air'] +
        df['safety_score'] * nw['safe'] +
        df['infra_score'] * nw['infra']
    )
    df = df.sort_values('weighted_score', ascending=False).reset_index(drop=True)

    st.markdown("---")
    st.subheader("🏅 Ранжированный список районов")

    for i, row in df.iterrows():
        color = DISTRICT_COLORS.get(row['district_name'], '#3b82f6')
        rank = i + 1
        medal = {1: '🥇', 2: '🥈', 3: '🥉'}.get(rank, f'#{rank}')
        st.markdown(f"""
        <div class="ranking-card">
            <div class="rank-badge">{medal}</div>
            <div style="flex:1">
                <div style="font-size:1.1rem;font-weight:700;color:{color}">{row['district_name']}</div>
                <div style="margin-top:4px">
                    <span class="pill" style="background:rgba(16,185,129,0.2);color:#10b981">💰 {row['affordability_score']:.0f}</span>
                    <span class="pill" style="background:rgba(59,130,246,0.2);color:#3b82f6">🌬️ {row['air_score']:.0f}</span>
                    <span class="pill" style="background:rgba(245,158,11,0.2);color:#f59e0b">🛡️ {row['safety_score']:.0f}</span>
                    <span class="pill" style="background:rgba(139,92,246,0.2);color:#8b5cf6">🏫 {row['infra_score']:.0f}</span>
                </div>
            </div>
            <div style="font-size:1.8rem;font-weight:700;color:{color}">{row['weighted_score']:.1f}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.plotly_chart(composite_bar(df, 'weighted_score'), use_container_width=True)
