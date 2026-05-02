import streamlit as st

DISTRICT_COLORS = {
    'Алмалинский': '#3b82f6',
    'Бостандыкский': '#8b5cf6',
    'Медеуский': '#f59e0b',
    'Ауэзовский': '#10b981',
    'Наурызбайский': '#06b6d4',
    'Алатауский': '#ef4444',
    'Жетысуский': '#ec4899',
    'Турксибский': '#f97316',
}

PLOTLY_TEMPLATE = "plotly_dark"
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e2e8f0"),
    template=PLOTLY_TEMPLATE,
)

def inject_css():
    st.markdown("""
    <style>
    /* Global dark background */
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #0a0e1a;
        color: #e2e8f0;
    }
    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #1e3a5f;
    }
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: #111827;
        border: 1px solid #1e3a5f;
        border-radius: 12px;
        padding: 16px;
    }
    [data-testid="stMetricValue"] { color: #3b82f6 !important; font-size: 2rem !important; }
    [data-testid="stMetricLabel"] { color: #64748b !important; }

    /* Headers */
    h1, h2, h3 { color: #e2e8f0 !important; }
    h1 { font-size: 2.2rem !important; font-weight: 700 !important; }

    /* Score card */
    .score-card {
        background: #111827;
        border: 1px solid #1e3a5f;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
    }
    .score-card h4 { margin: 0 0 12px 0; font-size: 1rem; }
    .score-label { color: #64748b; font-size: 0.75rem; margin-bottom: 2px; }
    .price-tag {
        background: #1e3a5f;
        border-radius: 8px;
        padding: 6px 12px;
        font-size: 0.9rem;
        color: #3b82f6;
        font-weight: 600;
        display: inline-block;
        margin-top: 8px;
    }
    .rank-badge {
        background: linear-gradient(135deg, #3b82f6, #8b5cf6);
        color: white;
        border-radius: 50%;
        width: 36px; height: 36px;
        display: inline-flex; align-items: center; justify-content: center;
        font-weight: 700; font-size: 1rem;
    }
    .pill {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        margin: 2px;
    }
    .ranking-card {
        background: #111827;
        border: 1px solid #1e3a5f;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 16px;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6, #1d4ed8);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 8px 20px;
    }
    .stButton > button:hover { opacity: 0.9; }

    /* Tabs */
    .stTabs [data-baseweb="tab"] { color: #64748b; }
    .stTabs [aria-selected="true"] { color: #3b82f6 !important; }

    /* Sliders */
    .stSlider .stSlider-handle { background: #3b82f6 !important; }

    /* DataFrames */
    [data-testid="stDataFrame"] { background: #111827 !important; }

    /* Info / warning boxes */
    .stAlert { border-radius: 10px !important; }

    /* Expander */
    .streamlit-expanderHeader { color: #e2e8f0 !important; background: #111827 !important; }
    </style>
    """, unsafe_allow_html=True)


def page_header(icon: str, title: str, subtitle: str = ""):
    st.markdown(f"""
    <div style="margin-bottom:24px">
        <h1 style="margin:0">{icon} {title}</h1>
        {"<p style='color:#64748b;margin:4px 0 0 0'>"+subtitle+"</p>" if subtitle else ""}
    </div>
    """, unsafe_allow_html=True)


def score_bar(label: str, value: float, color: str = "#3b82f6"):
    pct = max(0, min(100, value))
    st.markdown(f"<div class='score-label'>{label}: <b style='color:{color}'>{pct:.0f}</b></div>", unsafe_allow_html=True)
    st.progress(int(pct) / 100)
