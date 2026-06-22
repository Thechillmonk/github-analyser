import streamlit as st
import requests
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Github Analyzer", page_icon="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><circle cx='50' cy='50' r='45' fill='%23F59E0B'/><circle cx='50' cy='50' r='12' fill='%230A0A0F'/></svg>", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg: #0A0A0F;
    --bg-alt: #12121A;
    --card: #1A1A24;
    --card-glass: rgba(26, 26, 36, 0.6);
    --fg: #FAFAFA;
    --muted: #71717A;
    --accent: #F59E0B;
    --accent-glow: rgba(245, 158, 11, 0.15);
    --border: rgba(255, 255, 255, 0.08);
    --border-hover: rgba(255, 255, 255, 0.15);
}

.logo-container {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.8rem;
    margin-bottom: 0.3rem;
}
.logo-text {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.8rem;
    font-weight: 700;
    color: #F59E0B;
    letter-spacing: -0.02em;
}
.logo-text .analyzer {
    color: #FAFAFA;
    margin-left: 0.3rem;
}


.stApp {
    background-color: var(--bg);
    font-family: 'Inter', system-ui, sans-serif;
    color: var(--fg);
}

/* ── Ambient Background Orbs ── */
.stApp::before {
    content: '';
    position: fixed;
    top: -200px;
    left: 50%;
    transform: translateX(-50%);
    width: 800px;
    height: 600px;
    background: radial-gradient(ellipse, rgba(245, 158, 11, 0.04) 0%, transparent 70%);
    filter: blur(100px);
    pointer-events: none;
    z-index: 0;
}
.stApp::after {
    content: '';
    position: fixed;
    bottom: -300px;
    right: -200px;
    width: 600px;
    height: 600px;
    background: radial-gradient(ellipse, rgba(245, 158, 11, 0.025) 0%, transparent 70%);
    filter: blur(120px);
    pointer-events: none;
    z-index: 0;
}

.stApp > * { position: relative; z-index: 1; }

/* ── Typography ── */
h1, h2, h3, h4, h5, h6,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    font-family: 'Space Grotesk', system-ui, sans-serif !important;
    color: var(--fg) !important;
    letter-spacing: -0.025em;
    text-transform: none !important;
}

/* ── Section Headers ── */
.section-title {
    font-family: 'Space Grotesk', system-ui, sans-serif;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--muted);
    letter-spacing: 0.025em;
    text-transform: uppercase;
    margin: 2.5rem 0 1rem 0;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid var(--border);
}

/* ── Glass Card Base ── */
.glass-card {
    background: var(--card-glass);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.5rem;
    transition: all 300ms ease-out;
}
.glass-card:hover {
    border-color: var(--border-hover);
    background: rgba(26, 26, 36, 0.8);
    box-shadow: 0 10px 15px rgba(0, 0, 0, 0.3);
}

/* ── Hero Header ── */
.app-header {
    text-align: center;
    padding: 3rem 2rem 2.5rem;
    margin-bottom: 1rem;
    position: relative;
}
.app-header h1 {
    font-family: 'Space Grotesk', system-ui, sans-serif !important;
    font-size: 2.2rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.03em !important;
    margin: 0 0 0.5rem 0 !important;
    color: var(--fg) !important;
}
.app-header .subtitle {
    font-family: 'Inter', sans-serif;
    font-size: 0.95rem;
    color: var(--muted);
    letter-spacing: 0;
}
.app-header .accent-dot {
    display: inline-block;
    width: 6px;
    height: 6px;
    background: var(--accent);
    border-radius: 50%;
    margin: 0 0.4rem;
    vertical-align: middle;
    box-shadow: 0 0 12px rgba(245, 158, 11, 0.5);
}

/* ── Score Hero ── */
.score-hero {
    background: var(--card-glass);
    backdrop-filter: blur(8px);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2.5rem 2rem;
    text-align: center;
    margin: 1.5rem 0;
    position: relative;
    overflow: hidden;
}
.score-hero::before {
    content: '';
    position: absolute;
    top: 0;
    left: 50%;
    transform: translateX(-50%);
    width: 200px;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent), transparent);
}
.score-hero .label {
    font-family: 'Inter', sans-serif;
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--muted);
    font-weight: 500;
}
.score-hero .value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3.5rem;
    font-weight: 700;
    color: var(--fg);
    margin: 0.3rem 0;
    letter-spacing: -0.03em;
}
.score-hero .value .accent {
    color: var(--accent);
}

/* ── Stat Cards ── */
.stat-card {
    background: var(--card-glass);
    backdrop-filter: blur(8px);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem 1rem;
    text-align: center;
    transition: all 300ms ease-out;
}
.stat-card:hover {
    border-color: var(--border-hover);
    transform: translateY(-2px);
    box-shadow: 0 10px 15px rgba(0, 0, 0, 0.3);
}
.stat-card .label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
    margin-bottom: 0.4rem;
}
.stat-card .value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.5rem;
    font-weight: 600;
    color: var(--fg);
}

/* ── Detail Cards ── */
.detail-card {
    background: var(--card-glass);
    backdrop-filter: blur(8px);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem;
    text-align: center;
    min-height: 140px;
    transition: all 300ms ease-out;
}
.detail-card:hover {
    border-color: var(--border-hover);
    box-shadow: 0 0 0 1px rgba(245, 158, 11, 0.1), 0 0 20px rgba(245, 158, 11, 0.05);
}
.detail-card .cat-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
    font-weight: 500;
}
.detail-card .cat-max {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.55rem;
    color: rgba(113, 113, 122, 0.6);
    margin: 0.1rem 0 0.5rem;
}
.detail-card .score-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: var(--fg);
    letter-spacing: -0.02em;
}
.detail-card .score-max {
    font-size: 0.85rem;
    font-weight: 400;
    color: var(--muted);
}
.detail-card .detail-text {
    font-family: 'Inter', sans-serif;
    font-size: 0.65rem;
    color: var(--muted);
    margin-top: 0.5rem;
    line-height: 1.4;
}

/* ── Progress Bars ── */
.progress-track {
    background: rgba(255, 255, 255, 0.05);
    height: 4px;
    border-radius: 2px;
    margin: 0.5rem 0;
    overflow: hidden;
}
.progress-fill {
    height: 100%;
    background: var(--accent);
    border-radius: 2px;
    transition: width 0.5s ease-out;
    box-shadow: 0 0 8px rgba(245, 158, 11, 0.3);
}

/* ── Compare Cards ── */
.compare-card {
    background: var(--card-glass);
    backdrop-filter: blur(8px);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2rem 1.5rem;
    text-align: center;
    transition: all 300ms ease-out;
}
.compare-card:hover {
    border-color: var(--border-hover);
}
.compare-card .username {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: var(--fg);
    margin-bottom: 0.5rem;
    letter-spacing: -0.01em;
}
.compare-card .score {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.5rem;
    font-weight: 700;
    color: var(--fg);
    letter-spacing: -0.03em;
}
.compare-card .score .accent {
    color: var(--accent);
}
.compare-card .meta {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: var(--muted);
    letter-spacing: 0.02em;
}

/* ── Tech Badge ── */
.tech-badge {
    display: inline-block;
    background: rgba(245, 158, 11, 0.08);
    color: var(--accent);
    padding: 0.3rem 0.7rem;
    border: 1px solid rgba(245, 158, 11, 0.15);
    border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.02em;
    margin: 0.15rem;
    transition: all 200ms ease-out;
}
.tech-badge:hover {
    background: rgba(245, 158, 11, 0.15);
    border-color: rgba(245, 158, 11, 0.3);
    box-shadow: 0 0 12px rgba(245, 158, 11, 0.15);
}

/* ── VS Divider ── */
.vs-divider {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 62px;
}
.vs-divider span {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--muted);
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

/* ── Streamlit Overrides ── */
div[data-testid="stMetric"] {
    background: var(--card-glass) !important;
    backdrop-filter: blur(8px) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 1rem 1.2rem !important;
    transition: all 300ms ease-out !important;
}
div[data-testid="stMetric"]:hover {
    border-color: var(--border-hover) !important;
    transform: translateY(-1px);
    box-shadow: 0 8px 12px rgba(0, 0, 0, 0.25);
}
div[data-testid="stMetric"] label {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.6rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    color: var(--muted) !important;
    font-weight: 500 !important;
}
div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 1.5rem !important;
    font-weight: 600 !important;
    color: var(--fg) !important;
    letter-spacing: -0.02em !important;
}
div[data-testid="stMetric"] div[data-testid="stMetricDelta"] {
    color: var(--accent) !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    background: var(--card-glass);
    backdrop-filter: blur(8px);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.25rem;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.75rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.01em !important;
    color: var(--muted) !important;
    border-radius: 8px !important;
    border: none !important;
    padding: 0.6rem 1.2rem !important;
    transition: all 200ms ease-out !important;
}
.stTabs [data-baseweb="tab"]:hover {
    color: var(--fg) !important;
    background: rgba(255, 255, 255, 0.03) !important;
}
.stTabs [aria-selected="true"] {
    color: var(--fg) !important;
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
}

/* ── Buttons ── */
.stButton > button {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.01em !important;
    background: var(--accent) !important;
    color: var(--bg) !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.55rem 1.5rem !important;
    transition: all 200ms ease-out !important;
}
.stButton > button:hover {
    filter: brightness(1.1) !important;
    box-shadow: 0 0 20px rgba(245, 158, 11, 0.4) !important;
}
.stButton > button:active {
    transform: scale(0.98) !important;
}
.stButton > button:focus {
    box-shadow: 0 0 0 2px var(--accent), 0 0 0 4px rgba(245, 158, 11, 0.2) !important;
}

/* ── Text Inputs ── */
.stTextInput > div > div > input {
    background: var(--card-glass) !important;
    backdrop-filter: blur(8px) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--fg) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.85rem !important;
    padding: 0.6rem 0.8rem !important;
    transition: all 200ms ease-out !important;
}
.stTextInput > div > div > input:focus {
    border-color: rgba(245, 158, 11, 0.5) !important;
    box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.1), 0 0 20px rgba(245, 158, 11, 0.08) !important;
}
.stTextInput > div > div > input::placeholder {
    color: var(--muted) !important;
}
.stTextInput label {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.65rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    color: var(--muted) !important;
}

/* ── Spinner ── */
.stSpinner > div {
    border-color: rgba(245, 158, 11, 0.2) !important;
}
.stSpinner > div > div {
    border-top-color: var(--accent) !important;
}

/* ── Alerts ── */
.stAlert {
    background: var(--card-glass) !important;
    backdrop-filter: blur(8px) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--fg) !important;
}

/* ── Info Boxes ── */
.stAlert[data-baseweb="notification"] {
    background: rgba(245, 158, 11, 0.05) !important;
    border-color: rgba(245, 158, 11, 0.15) !important;
}

/* ── DataFrame ── */
.stDataFrame {
    border-radius: 12px !important;
    overflow: hidden;
    border: 1px solid var(--border);
}

/* ── Scrollbar ── */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}
::-webkit-scrollbar-track {
    background: transparent;
}
::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
    background: rgba(255, 255, 255, 0.2);
}

footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ─── HEADER ──────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <div class="logo-container">
        <svg width="64" height="64" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="grad1" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" style="stop-color:#F59E0B;stop-opacity:1" />
                    <stop offset="100%" style="stop-color:#D97706;stop-opacity:1" />
                </linearGradient>
            </defs>
            <g fill="none" stroke="url(#grad1)" stroke-width="3.5" stroke-linecap="round">
                <path d="M50 15 Q65 20, 62 35 Q59 50, 45 48 Q31 46, 33 32 Q35 18, 50 15"/>
                <path d="M50 15 Q35 20, 38 35 Q41 50, 55 48 Q69 46, 67 32 Q65 18, 50 15"/>
                <path d="M50 85 Q65 80, 62 65 Q59 50, 45 52 Q31 54, 33 68 Q35 82, 50 85"/>
                <path d="M50 85 Q35 80, 38 65 Q41 50, 55 52 Q69 54, 67 68 Q65 82, 50 85"/>
                <path d="M15 50 Q20 35, 35 38 Q50 41, 48 55 Q46 69, 32 67 Q18 65, 15 50"/>
                <path d="M15 50 Q20 65, 35 62 Q50 59, 48 45 Q46 31, 32 33 Q18 35, 15 50"/>
                <path d="M85 50 Q80 35, 65 38 Q50 41, 52 55 Q54 69, 68 67 Q82 65, 85 50"/>
                <path d="M85 50 Q80 65, 65 62 Q50 59, 52 45 Q54 31, 68 33 Q82 35, 85 50"/>
                <path d="M22 22 Q35 25, 38 38 Q41 51, 28 48 Q15 45, 18 32 Q21 19, 22 22"/>
                <path d="M78 22 Q65 25, 62 38 Q59 51, 72 48 Q85 45, 82 32 Q79 19, 78 22"/>
                <path d="M22 78 Q35 75, 38 62 Q41 49, 28 52 Q15 55, 18 68 Q21 81, 22 78"/>
                <path d="M78 78 Q65 75, 62 62 Q59 49, 72 52 Q85 55, 82 68 Q79 81, 78 78"/>
            </g>
            <circle cx="50" cy="50" r="5" fill="url(#grad1)"/>
        </svg>
        <span class="logo-text">Github<span class="analyzer"> Analyzer</span></span>
    </div>
    <p class="subtitle">
        Analyze profiles
        <span class="accent-dot"></span>
        repositories
        <span class="accent-dot"></span>
        contribution patterns
        <span class="accent-dot"></span>
        developer insights
    </p>
</div>
""", unsafe_allow_html=True)

API_BASE_URL = "http://127.0.0.1:8000/api"

tab1, tab2, tab3, tab4 = st.tabs(["Profile Analysis", "Repository Analytics", "Developer Comparison", "Profile Improvement"])

# ─── SECTION HEADER HELPER ──────────────────────────────
def section_header(title):
    return f'<div class="section-title">{title}</div>'

# ─── TAB 1: PROFILE ANALYSIS ────────────────────────────
with tab1:
    col_search, col_btn = st.columns([5, 1])
    with col_search:
        username = st.text_input("GitHub Username", key="profile_username", placeholder="e.g. torvalds")
    with col_btn:
        st.write("")
        st.write("")
        analyze = st.button("Analyze", key="analyze_profile", use_container_width=True)

    if analyze and username:
        with st.spinner("Fetching profile data from GitHub..."):
            try:
                response = requests.get(f"{API_BASE_URL}/profile/{username}")
                if response.status_code == 200:
                    data = response.json()
                    profile = data["profile"]
                    score = data["developer_score"]
                    repos = data["repositories"]
                    techs = data["technologies"]

                    # ── Avatar + name ──
                    avatar_url = profile.get("avatar_url", "")
                    name = profile.get("name", username)
                    bio = profile.get("bio", "")

                    col_avatar, col_info = st.columns([1, 5])
                    with col_avatar:
                        if avatar_url:
                            st.image(avatar_url, width=72)
                    with col_info:
                        st.markdown(f"### {name}")
                        if bio:
                            st.caption(bio)
                        st.caption(f"@{username} · {profile.get('public_repos', 0)} public repos")

                    # ── Score hero ──
                    score_val = score.get("total_score", 0)
                    max_val = score.get("max_score", 100)
                    st.markdown(f"""
                    <div class="score-hero">
                        <div class="label">Overall Developer Score</div>
                        <div class="value">{score_val} <span class="accent">/ {max_val}</span></div>
                    </div>
                    """, unsafe_allow_html=True)

                    # ── Quick stats ──
                    c1, c2, c3, c4, c5 = st.columns(5)
                    with c1:
                        st.metric("Followers", profile.get("followers", 0))
                    with c2:
                        st.metric("Following", profile.get("following", 0))
                    with c3:
                        st.metric("Public Repos", profile.get("public_repos", 0))
                    with c4:
                        total_stars = sum(r.get("stars", 0) for r in repos)
                        st.metric("Total Stars", total_stars)
                    with c5:
                        account_age = profile.get("created_at", "")
                        if account_age:
                            from datetime import datetime
                            try:
                                created = datetime.fromisoformat(account_age.replace("Z", "+00:00"))
                                age_years = (datetime.now().astimezone() - created).days // 365
                                st.metric("Account Age", f"{age_years} yrs")
                            except:
                                st.metric("Account Age", "N/A")
                        else:
                            st.metric("Account Age", "N/A")

                    # ── Score breakdown ──
                    st.markdown(section_header("Score Breakdown"), unsafe_allow_html=True)

                    score_items = [
                        ("repository_quality", "Repository Quality", 30),
                        ("activity", "Activity", 20),
                        ("stars", "Stars Impact", 20),
                        ("followers", "Followers", 15),
                        ("consistency", "Consistency", 15),
                    ]

                    cols = st.columns(5)
                    for i, (key, label, max_pts) in enumerate(score_items):
                        with cols[i]:
                            val = score.get(key, 0)
                            detail = score.get(f"{key}_detail", "")
                            pct = int((val / max_pts) * 100) if max_pts > 0 else 0
                            st.markdown(f"""
                            <div class="detail-card">
                                <div class="cat-label">{label}</div>
                                <div class="cat-max">MAX {max_pts}</div>
                                <div class="score-val">{val}<span class="score-max">/{max_pts}</span></div>
                                <div class="progress-track">
                                    <div class="progress-fill" style="width:{pct}%"></div>
                                </div>
                                <div class="detail-text">{detail}</div>
                            </div>
                            """, unsafe_allow_html=True)

                    # ── Radar + Progress ──
                    col_radar, col_bars = st.columns([1, 1])

                    with col_radar:
                        st.markdown(section_header("Score Radar"), unsafe_allow_html=True)
                        categories = ['Repo Quality', 'Activity', 'Stars', 'Followers', 'Consistency']
                        cat_keys = ['repository_quality', 'activity', 'stars', 'followers', 'consistency']
                        values = [score.get(c, 0) for c in cat_keys]

                        fig_radar = go.Figure()
                        fig_radar.add_trace(go.Scatterpolar(
                            r=values + [values[0]],
                            theta=categories + [categories[0]],
                            fill='toself',
                            fillcolor='rgba(245, 158, 11, 0.1)',
                            line=dict(color='#F59E0B', width=2),
                            name='Score'
                        ))
                        fig_radar.update_layout(
                            polar=dict(
                                radialaxis=dict(visible=True, range=[0, 30], showticklabels=False, gridcolor='rgba(255,255,255,0.05)', linecolor='rgba(255,255,255,0.08)'),
                                angularaxis=dict(gridcolor='rgba(255,255,255,0.05)', linecolor='rgba(255,255,255,0.08)', tickfont=dict(color='#71717A', family='Inter', size=11)),
                                bgcolor='rgba(0,0,0,0)'
                            ),
                            showlegend=False,
                            height=320,
                            margin=dict(t=30, b=30, l=50, r=50),
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)'
                        )
                        st.plotly_chart(fig_radar, use_container_width=True)

                    with col_bars:
                        st.markdown(section_header("Score Progress"), unsafe_allow_html=True)
                        for key, label, max_pts in score_items:
                            val = score.get(key, 0)
                            detail = score.get(f"{key}_detail", "")
                            pct = int((val / max_pts) * 100) if max_pts > 0 else 0
                            st.markdown(f"""
                            <div style="margin-bottom:1rem">
                                <div style="display:flex;justify-content:space-between;margin-bottom:0.3rem">
                                    <span style="font-family:'Inter',sans-serif;font-size:0.75rem;font-weight:500;color:#FAFAFA">{label}</span>
                                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.75rem;color:#F59E0B">{val}/{max_pts}</span>
                                </div>
                                <div class="progress-track">
                                    <div class="progress-fill" style="width:{pct}%"></div>
                                </div>
                                <div style="font-family:'Inter',sans-serif;font-size:0.65rem;color:#71717A;margin-top:0.25rem">{detail}</div>
                            </div>
                            """, unsafe_allow_html=True)

                    # ── Tech stack ──
                    st.markdown(section_header("Technology Stack"), unsafe_allow_html=True)
                    if techs:
                        badges = " ".join([f'<span class="tech-badge">{lang}</span>' for lang in list(techs.keys())[:10]])
                        st.markdown(f'<div style="line-height:2.2">{badges}</div>', unsafe_allow_html=True)

                        col_tech_pie, col_tech_bar = st.columns(2)
                        with col_tech_pie:
                            fig_tech = px.pie(
                                names=list(techs.keys()),
                                values=list(techs.values()),
                                hole=0.55,
                                color_discrete_sequence=['#F59E0B', '#FDE68A', '#1E3D59', '#71717A', '#52525B', '#27272A', 'rgba(245,158,11,0.5)', 'rgba(253,230,138,0.5)']
                            )
                            fig_tech.update_traces(textposition='inside', textinfo='percent+label', textfont_size=11, textfont_color='#FAFAFA')
                            fig_tech.update_layout(
                                showlegend=False,
                                height=320,
                                margin=dict(t=10, b=10, l=10, r=10),
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)'
                            )
                            st.plotly_chart(fig_tech, use_container_width=True)
                        with col_tech_bar:
                            fig_tech_bar = px.bar(
                                x=list(techs.values()), y=list(techs.keys()),
                                orientation='h',
                                color=list(techs.values()),
                                color_continuous_scale=[[0, '#27272A'], [1, '#F59E0B']]
                            )
                            fig_tech_bar.update_layout(
                                showlegend=False, height=320,
                                margin=dict(t=10, b=10, l=10, r=10),
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', tickfont=dict(color='#71717A', family='Inter', size=10)),
                                yaxis=dict(showgrid=False, autorange='reversed', tickfont=dict(color='#71717A', family='Inter', size=10)),
                                coloraxis=dict(showscale=False)
                            )
                            st.plotly_chart(fig_tech_bar, use_container_width=True)
                    else:
                        st.info("No language data found.")

                    # ── Repo quality ──
                    st.markdown(section_header("Repository Quality Scores"), unsafe_allow_html=True)
                    if repos:
                        repo_names = [r["name"] for r in repos]
                        quality_scores = [r.get("quality_score", 0) for r in repos]

                        fig_bar = go.Figure()
                        fig_bar.add_trace(go.Bar(
                            x=repo_names, y=quality_scores,
                            marker=dict(
                                color=quality_scores,
                                colorscale=[[0, '#27272A'], [0.5, '#F59E0B'], [1, '#FDE68A']],
                                line=dict(width=0),
                                cornerradius=4
                            ),
                            text=quality_scores,
                            textposition='outside',
                            textfont=dict(size=11, color='#71717A', family='Inter')
                        ))
                        fig_bar.update_layout(
                            xaxis_title="Repository",
                            yaxis_title="Quality Score",
                            height=350,
                            margin=dict(t=20, b=40),
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            xaxis=dict(showgrid=False, tickfont=dict(color='#71717A', family='Inter', size=10), title_font=dict(color='#71717A', family='Inter', size=11)),
                            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', tickfont=dict(color='#71717A', family='Inter', size=10), title_font=dict(color='#71717A', family='Inter', size=11))
                        )
                        st.plotly_chart(fig_bar, use_container_width=True)

                        # ── Repo table ──
                        st.markdown(section_header("All Repositories"), unsafe_allow_html=True)
                        repo_table = [{
                            "Name": r["name"],
                            "Language": r.get("language") or "N/A",
                            "Stars": r["stars"],
                            "Forks": r["forks"],
                            "Commits": r["commits_count"],
                            "Contributors": r["contributors_count"],
                            "Quality": r.get("quality_score", 0)
                        } for r in repos]
                        st.dataframe(repo_table, use_container_width=True, hide_index=True)

                else:
                    st.error("Could not fetch profile. Check the username and try again.")
            except Exception as e:
                st.error(f"Error: {str(e)}")

# ─── TAB 2: REPOSITORY ANALYTICS ────────────────────────
with tab2:
    col_search, col_btn = st.columns([5, 1])
    with col_search:
        repo_username = st.text_input("GitHub Username", key="repo_username", placeholder="e.g. facebook")
    with col_btn:
        st.write("")
        st.write("")
        analyze_repos = st.button("Analyze", key="analyze_repos", use_container_width=True)

    if analyze_repos and repo_username:
        with st.spinner("Fetching repository data..."):
            try:
                response = requests.get(f"{API_BASE_URL}/repositories/{repo_username}")
                if response.status_code == 200:
                    data = response.json()
                    repos = data["repositories"]

                    if repos:
                        total_stars = sum(r["stars"] for r in repos)
                        total_forks = sum(r["forks"] for r in repos)
                        total_commits = sum(r["commits"] for r in repos)
                        avg_quality = sum(r["quality_score"] for r in repos) // len(repos)

                        c1, c2, c3, c4 = st.columns(4)
                        with c1:
                            st.metric("Total Repos", len(repos))
                        with c2:
                            st.metric("Total Stars", total_stars)
                        with c3:
                            st.metric("Total Forks", total_forks)
                        with c4:
                            st.metric("Avg Quality", avg_quality)

                        col_chart1, col_chart2 = st.columns(2)

                        with col_chart1:
                            st.markdown(section_header("Stars vs Forks"), unsafe_allow_html=True)
                            fig_grouped = go.Figure()
                            fig_grouped.add_trace(go.Bar(
                                name='Stars', x=[r["name"] for r in repos], y=[r["stars"] for r in repos],
                                marker_color='#F59E0B', cornerradius=4
                            ))
                            fig_grouped.add_trace(go.Bar(
                                name='Forks', x=[r["name"] for r in repos], y=[r["forks"] for r in repos],
                                marker_color='#27272A', cornerradius=4
                            ))
                            fig_grouped.update_layout(
                                barmode='group', height=350,
                                margin=dict(t=20, b=40),
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                legend=dict(orientation='h', y=1.12, x=0.5, xanchor='center', font=dict(color='#71717A', family='Inter', size=11)),
                                xaxis=dict(showgrid=False, tickfont=dict(color='#71717A', family='Inter', size=10)),
                                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', tickfont=dict(color='#71717A', family='Inter', size=10))
                            )
                            st.plotly_chart(fig_grouped, use_container_width=True)

                        with col_chart2:
                            st.markdown(section_header("Quality Scores"), unsafe_allow_html=True)
                            fig_quality = go.Figure()
                            fig_quality.add_trace(go.Bar(
                                x=[r["name"] for r in repos],
                                y=[r["quality_score"] for r in repos],
                                marker=dict(
                                    color=[r["quality_score"] for r in repos],
                                    colorscale=[[0, '#27272A'], [0.5, '#F59E0B'], [1, '#FDE68A']],
                                    cornerradius=4
                                ),
                                text=[r["quality_score"] for r in repos],
                                textposition='outside',
                                textfont=dict(color='#71717A', family='Inter', size=11)
                            ))
                            fig_quality.update_layout(
                                height=350,
                                margin=dict(t=20, b=40),
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                xaxis=dict(showgrid=False, tickfont=dict(color='#71717A', family='Inter', size=10)),
                                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', tickfont=dict(color='#71717A', family='Inter', size=10))
                            )
                            st.plotly_chart(fig_quality, use_container_width=True)

                        # ── Language distribution ──
                        st.markdown(section_header("Language Distribution"), unsafe_allow_html=True)
                        lang_count = {}
                        for r in repos:
                            lang = r.get("language") or "Unknown"
                            lang_count[lang] = lang_count.get(lang, 0) + 1

                        col_pie, col_bar = st.columns(2)
                        with col_pie:
                            fig_lang_pie = px.pie(
                                names=list(lang_count.keys()),
                                values=list(lang_count.values()),
                                hole=0.5,
                                color_discrete_sequence=['#F59E0B', '#FDE68A', '#1E3D59', '#71717A', '#52525B', '#27272A']
                            )
                            fig_lang_pie.update_traces(textposition='inside', textinfo='percent+label', textfont_color='#FAFAFA')
                            fig_lang_pie.update_layout(
                                showlegend=False, height=300,
                                margin=dict(t=10, b=10, l=10, r=10),
                                paper_bgcolor='rgba(0,0,0,0)'
                            )
                            st.plotly_chart(fig_lang_pie, use_container_width=True)

                        with col_bar:
                            fig_lang_bar = px.bar(
                                x=list(lang_count.keys()), y=list(lang_count.values()),
                                color=list(lang_count.keys()),
                                color_discrete_sequence=['#F59E0B', '#FDE68A', '#1E3D59', '#71717A', '#52525B', '#27272A']
                            )
                            fig_lang_bar.update_layout(
                                showlegend=False, height=300,
                                margin=dict(t=10, b=10, l=10, r=10),
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                xaxis=dict(showgrid=False, tickfont=dict(color='#71717A', family='Inter', size=10)),
                                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', tickfont=dict(color='#71717A', family='Inter', size=10))
                            )
                            st.plotly_chart(fig_lang_bar, use_container_width=True)

                        # ── Data table ──
                        st.markdown(section_header("Repository Details"), unsafe_allow_html=True)
                        table_data = [{
                            "Name": r["name"],
                            "Language": r.get("language") or "N/A",
                            "Stars": r["stars"],
                            "Forks": r["forks"],
                            "Commits": r["commits"],
                            "Contributors": r["contributors"],
                            "Quality": r["quality_score"]
                        } for r in repos]
                        st.dataframe(table_data, use_container_width=True, hide_index=True)
                    else:
                        st.info("No repositories found.")
                else:
                    st.error("Could not fetch repositories. Check the username and try again.")
            except Exception as e:
                st.error(f"Error: {str(e)}")

# ─── TAB 3: DEVELOPER COMPARISON ────────────────────────
with tab3:
    col1, col_sep, col2, col_btn = st.columns([3, 0.5, 3, 1.5])
    with col1:
        user1 = st.text_input("Developer I", key="compare_user1", placeholder="e.g. torvalds")
    with col_sep:
        st.markdown("""<div class="vs-divider"><span>vs</span></div>""", unsafe_allow_html=True)
    with col2:
        user2 = st.text_input("Developer II", key="compare_user2", placeholder="e.g. gaearon")
    with col_btn:
        st.write("")
        st.write("")
        compare_btn = st.button("Compare", key="compare_devs", use_container_width=True)

    if compare_btn and user1 and user2:
        with st.spinner("Comparing developers..."):
            try:
                response = requests.get(f"{API_BASE_URL}/compare/{user1}/{user2}")
                if response.status_code == 200:
                    data = response.json()
                    u1 = data["user1"]
                    u2 = data["user2"]

                    # ── Side-by-side cards ──
                    c1, c2 = st.columns(2)
                    with c1:
                        score1 = u1["score"]["total_score"]
                        max1 = u1["score"].get("max_score", 100)
                        st.markdown(f"""
                        <div class="compare-card">
                            <div class="username">{u1['username']}</div>
                            <div class="score">{score1} <span class="accent">/ {max1}</span></div>
                            <div class="meta">{u1.get('repositories', 0)} repos · {u1['profile'].get('followers', 0)} followers</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with c2:
                        score2 = u2["score"]["total_score"]
                        max2 = u2["score"].get("max_score", 100)
                        st.markdown(f"""
                        <div class="compare-card">
                            <div class="username">{u2['username']}</div>
                            <div class="score">{score2} <span class="accent">/ {max2}</span></div>
                            <div class="meta">{u2.get('repositories', 0)} repos · {u2['profile'].get('followers', 0)} followers</div>
                        </div>
                        """, unsafe_allow_html=True)

                    # ── Score breakdown ──
                    st.markdown(section_header("Score Breakdown"), unsafe_allow_html=True)
                    categories = ['Repository Quality', 'Activity', 'Stars', 'Followers', 'Consistency']
                    cat_keys = ['repository_quality', 'activity', 'stars', 'followers', 'consistency']
                    max_vals = [30, 20, 20, 15, 15]

                    cols = st.columns(5)
                    for i, (cat, key, mx) in enumerate(zip(categories, cat_keys, max_vals)):
                        with cols[i]:
                            v1 = u1["score"].get(key, 0)
                            v2 = u2["score"].get(key, 0)
                            st.markdown(f"""
                            <div class="detail-card">
                                <div class="cat-label">{cat}</div>
                                <div class="cat-max">MAX {mx}</div>
                                <div style="display:flex;justify-content:center;gap:1rem;margin:0.5rem 0">
                                    <div>
                                        <div style="font-family:'JetBrains Mono',monospace;font-size:0.55rem;color:#71717A;text-transform:uppercase;letter-spacing:0.05em">{u1['username']}</div>
                                        <div class="score-val" style="color:#F59E0B">{v1}</div>
                                    </div>
                                    <div style="width:1px;background:rgba(255,255,255,0.08)"></div>
                                    <div>
                                        <div style="font-family:'JetBrains Mono',monospace;font-size:0.55rem;color:#71717A;text-transform:uppercase;letter-spacing:0.05em">{u2['username']}</div>
                                        <div class="score-val" style="color:#FAFAFA">{v2}</div>
                                    </div>
                                </div>
                                <div style="display:flex;gap:4px;margin-top:0.3rem">
                                    <div style="flex:1">
                                        <div class="progress-track">
                                            <div class="progress-fill" style="width:{int(v1/mx*100)}%"></div>
                                        </div>
                                    </div>
                                    <div style="flex:1">
                                        <div class="progress-track">
                                            <div class="progress-fill" style="width:{int(v2/mx*100)}%;background:#FAFAFA;box-shadow:0 0 8px rgba(250,250,250,0.2)"></div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                    # ── Radar chart ──
                    st.markdown(section_header("Radar Comparison"), unsafe_allow_html=True)

                    fig_radar = go.Figure()
                    fig_radar.add_trace(go.Scatterpolar(
                        r=[u1["score"][k] for k in cat_keys] + [u1["score"][cat_keys[0]]],
                        theta=categories + [categories[0]],
                        fill='toself',
                        fillcolor='rgba(245, 158, 11, 0.1)',
                        line=dict(color='#F59E0B', width=2.5),
                        name=u1['username']
                    ))
                    fig_radar.add_trace(go.Scatterpolar(
                        r=[u2["score"][k] for k in cat_keys] + [u2["score"][cat_keys[0]]],
                        theta=categories + [categories[0]],
                        fill='toself',
                        fillcolor='rgba(250, 250, 250, 0.05)',
                        line=dict(color='#FAFAFA', width=2.5),
                        name=u2['username']
                    ))
                    fig_radar.update_layout(
                        polar=dict(
                            radialaxis=dict(visible=True, range=[0, 30], showticklabels=False, gridcolor='rgba(255,255,255,0.05)', linecolor='rgba(255,255,255,0.08)'),
                            angularaxis=dict(gridcolor='rgba(255,255,255,0.05)', linecolor='rgba(255,255,255,0.08)', tickfont=dict(color='#71717A', family='Inter', size=11)),
                            bgcolor='rgba(0,0,0,0)'
                        ),
                        showlegend=True,
                        legend=dict(orientation='h', y=-0.15, x=0.5, xanchor='center', font=dict(color='#71717A', family='Inter', size=11)),
                        height=420,
                        margin=dict(t=40, b=60),
                        paper_bgcolor='rgba(0,0,0,0)'
                    )
                    st.plotly_chart(fig_radar, use_container_width=True)

                    # ── Detailed breakdown ──
                    st.markdown(section_header("Detailed Breakdown"), unsafe_allow_html=True)
                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown(f"**{u1['username']}**")
                        for cat, key, mx in zip(categories, cat_keys, max_vals):
                            val = u1["score"].get(key, 0)
                            detail = u1["score"].get(f"{key}_detail", "")
                            pct = val / mx if mx > 0 else 0
                            st.markdown(f"""
                            <div style="margin-bottom:1rem">
                                <div style="display:flex;justify-content:space-between;margin-bottom:0.3rem">
                                    <span style="font-family:'Inter',sans-serif;font-size:0.75rem;font-weight:500;color:#FAFAFA">{cat}</span>
                                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.75rem;color:#F59E0B">{val}/{mx}</span>
                                </div>
                                <div class="progress-track">
                                    <div class="progress-fill" style="width:{int(pct*100)}%"></div>
                                </div>
                                <div style="font-family:'Inter',sans-serif;font-size:0.65rem;color:#71717A;margin-top:0.25rem">{detail}</div>
                            </div>
                            """, unsafe_allow_html=True)
                    with c2:
                        st.markdown(f"**{u2['username']}**")
                        for cat, key, mx in zip(categories, cat_keys, max_vals):
                            val = u2["score"].get(key, 0)
                            detail = u2["score"].get(f"{key}_detail", "")
                            pct = val / mx if mx > 0 else 0
                            st.markdown(f"""
                            <div style="margin-bottom:1rem">
                                <div style="display:flex;justify-content:space-between;margin-bottom:0.3rem">
                                    <span style="font-family:'Inter',sans-serif;font-size:0.75rem;font-weight:500;color:#FAFAFA">{cat}</span>
                                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.75rem;color:#FAFAFA">{val}/{mx}</span>
                                </div>
                                <div class="progress-track">
                                    <div class="progress-fill" style="width:{int(pct*100)}%;background:#FAFAFA;box-shadow:0 0 8px rgba(250,250,250,0.2)"></div>
                                </div>
                                <div style="font-family:'Inter',sans-serif;font-size:0.65rem;color:#71717A;margin-top:0.25rem">{detail}</div>
                            </div>
                            """, unsafe_allow_html=True)

                    # ── Bar comparison ──
                    st.markdown(section_header("Head-to-Head"), unsafe_allow_html=True)
                    fig_bar = go.Figure()
                    fig_bar.add_trace(go.Bar(
                        name=u1['username'], x=categories,
                        y=[u1["score"][k] for k in cat_keys],
                        marker_color='#F59E0B', cornerradius=4
                    ))
                    fig_bar.add_trace(go.Bar(
                        name=u2['username'], x=categories,
                        y=[u2["score"][k] for k in cat_keys],
                        marker_color='#52525B', cornerradius=4
                    ))
                    fig_bar.update_layout(
                        barmode='group', height=350,
                        margin=dict(t=20, b=40),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        legend=dict(orientation='h', y=1.1, x=0.5, xanchor='center', font=dict(color='#71717A', family='Inter', size=11)),
                        xaxis=dict(showgrid=False, tickfont=dict(color='#71717A', family='Inter', size=10)),
                        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', tickfont=dict(color='#71717A', family='Inter', size=10))
                    )
                    st.plotly_chart(fig_bar, use_container_width=True)

                else:
                    st.error("Could not compare developers. Check usernames and try again.")
            except Exception as e:
                st.error(f"Error: {str(e)}")

# ─── TAB 4: PROFILE IMPROVEMENT ─────────────────────────
with tab4:
    col_search, col_btn = st.columns([5, 1])
    with col_search:
        improve_username = st.text_input("GitHub Username", key="improve_username", placeholder="e.g. your-username")
    with col_btn:
        st.write("")
        st.write("")
        analyze_improve = st.button("Analyze", key="analyze_improve", use_container_width=True)

    if analyze_improve and improve_username:
        with st.spinner("Analyzing profile against top developers..."):
            try:
                response = requests.get(f"{API_BASE_URL}/improvement/{improve_username}")
                if response.status_code == 200:
                    data = response.json()
                    user = data["user"]
                    benchmarks = data["benchmarks"]
                    avg_benchmark = data["avg_benchmark"]
                    gaps = data["gaps"]
                    suggestions = data["suggestions"]
                    improvement_score = data["improvement_score"]

                    # ── User Overview ──
                    col_avatar, col_info = st.columns([1, 4])
                    with col_avatar:
                        if user.get("avatar_url"):
                            st.image(user["avatar_url"], width=72)
                    with col_info:
                        st.markdown(f"### {user.get('name', improve_username)}")
                        if user.get("bio"):
                            st.caption(user["bio"])
                        st.caption(f"@{improve_username} · {user.get('public_repos', 0)} repos · {user.get('followers', 0)} followers")

                    # ── Improvement Score ──
                    score_color = "#F59E0B" if improvement_score >= 50 else "#EF4444"
                    st.markdown(f"""
                    <div class="score-hero">
                        <div class="label">Profile Improvement Score</div>
                        <div class="value" style="color:{score_color}">{improvement_score}<span class="accent">%</span></div>
                        <div style="font-family:'Inter',sans-serif;font-size:0.75rem;color:#71717A;margin-top:0.3rem">
                            How your profile compares to top developers
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # ── Gap Analysis ──
                    st.markdown(section_header("Gap Analysis vs Top Developers"), unsafe_allow_html=True)

                    gap_items = [
                        ("followers", "Followers", "👥"),
                        ("public_repos", "Public Repos", "📦"),
                        ("total_stars", "Total Stars", "⭐"),
                        ("quality", "Code Quality", "💎")
                    ]

                    cols = st.columns(4)
                    for i, (key, label, icon) in enumerate(gap_items):
                        with cols[i]:
                            gap = gaps[key]
                            pct = gap["pct"]
                            color = "#F59E0B" if pct >= 50 else "#EF4444" if pct < 25 else "#F59E0B"
                            st.markdown(f"""
                            <div class="detail-card">
                                <div class="cat-label">{icon} {label}</div>
                                <div class="cat-max">BENCHMARK: {gap['benchmark']:,}</div>
                                <div class="score-val" style="color:{color}">{gap['user']:,}</div>
                                <div class="progress-track" style="margin:0.8rem 0">
                                    <div class="progress-fill" style="width:{pct}%;background:{color}"></div>
                                </div>
                                <div class="detail-text">{pct}% of benchmark</div>
                            </div>
                            """, unsafe_allow_html=True)

                    # ── Top Developer Benchmarks ──
                    st.markdown(section_header("Top Developer Benchmarks"), unsafe_allow_html=True)

                    bench_cols = st.columns(min(len(benchmarks), 5))
                    for i, bench in enumerate(benchmarks[:5]):
                        with bench_cols[i]:
                            st.markdown(f"""
                            <div class="glass-card" style="padding:1rem;text-align:center">
                                <div style="font-family:'Space Grotesk',sans-serif;font-size:0.85rem;font-weight:600;color:#FAFAFA;margin-bottom:0.3rem">
                                    {bench['username']}
                                </div>
                                <div style="font-family:'JetBrains Mono',monospace;font-size:0.6rem;color:#71717A;margin-bottom:0.5rem">
                                    Score: {bench['score']}/100
                                </div>
                                <div style="display:flex;justify-content:center;gap:0.8rem;font-size:0.6rem;color:#71717A">
                                    <div>
                                        <div style="color:#F59E0B;font-weight:600">{bench['followers']:,}</div>
                                        followers
                                    </div>
                                    <div>
                                        <div style="color:#F59E0B;font-weight:600">{bench['total_stars']:,}</div>
                                        stars
                                    </div>
                                </div>
                                <div style="margin-top:0.5rem">
                                    {"".join([f'<span style="display:inline-block;background:rgba(245,158,11,0.08);color:#F59E0B;padding:0.15rem 0.4rem;border-radius:4px;font-size:0.55rem;margin:0.1rem;font-family:JetBrains Mono,monospace">{r.get("language", "N/A")}</span>' for r in bench.get('top_repos', []) if r.get('language')])}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                    # ── Improvement Suggestions ──
                    st.markdown(section_header("Improvement Roadmap"), unsafe_allow_html=True)

                    for idx, suggestion in enumerate(suggestions):
                        priority = suggestion["priority"]
                        priority_colors = {"high": "#EF4444", "medium": "#F59E0B", "low": "#22C55E", "info": "#3B82F6"}
                        priority_labels = {"high": "HIGH PRIORITY", "medium": "MEDIUM", "low": "LOW", "info": "INFO"}
                        color = priority_colors.get(priority, "#71717A")

                        tips_html = "".join([f'<li style="margin-bottom:0.3rem">{tip}</li>' for tip in suggestion["tips"]])

                        st.markdown(f"""
                        <div class="glass-card" style="margin-bottom:1rem;border-left:3px solid {color}">
                            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem">
                                <div>
                                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.55rem;color:{color};text-transform:uppercase;letter-spacing:0.05em;background:{color}15;padding:0.2rem 0.5rem;border-radius:4px">{priority_labels[priority]}</span>
                                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.55rem;color:#71717A;margin-left:0.5rem">{suggestion['category']}</span>
                                </div>
                            </div>
                            <div style="font-family:'Space Grotesk',sans-serif;font-size:1.1rem;font-weight:600;color:#FAFAFA;margin-bottom:0.3rem">
                                {suggestion['title']}
                            </div>
                            <div style="display:flex;gap:2rem;margin-bottom:0.8rem;font-size:0.75rem">
                                <div>
                                    <span style="color:#71717A">Current: </span>
                                    <span style="color:#FAFAFA;font-weight:500">{suggestion['current']}</span>
                                </div>
                                <div>
                                    <span style="color:#71717A">Target: </span>
                                    <span style="color:#F59E0B;font-weight:500">{suggestion['target']}</span>
                                </div>
                            </div>
                            <div style="font-family:'Inter',sans-serif;font-size:0.75rem;color:#FAFAFA">
                                <ul style="margin:0;padding-left:1.2rem;line-height:1.8">
                                    {tips_html}
                                </ul>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                    # ── Technology Gap ──
                    if user.get("technologies"):
                        st.markdown(section_header("Your Technology Stack"), unsafe_allow_html=True)
                        techs = user["technologies"]
                        badges = " ".join([f'<span class="tech-badge">{lang}</span>' for lang in list(techs.keys())[:10]])
                        st.markdown(f'<div style="line-height:2.2">{badges}</div>', unsafe_allow_html=True)

                        # Tech chart
                        fig_tech = px.pie(
                            names=list(techs.keys()),
                            values=list(techs.values()),
                            hole=0.55,
                            color_discrete_sequence=['#F59E0B', '#FDE68A', '#1E3D59', '#71717A', '#52525B', '#27272A']
                        )
                        fig_tech.update_traces(textposition='inside', textinfo='percent+label', textfont_size=11, textfont_color='#FAFAFA')
                        fig_tech.update_layout(
                            showlegend=False,
                            height=280,
                            margin=dict(t=10, b=10, l=10, r=10),
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)'
                        )
                        st.plotly_chart(fig_tech, use_container_width=True)

                else:
                    st.error("Could not analyze profile. Check the username and try again.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
