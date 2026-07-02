import streamlit as st

CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #f3f2fb !important;
}

/* ── Force bright text on all native Streamlit markdown elements ── */
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span,
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4,
.stMarkdown strong, .stMarkdown em, .stMarkdown a {
    color: #f3f2fb !important;
}
.report-panel .stMarkdown, .report-panel .stMarkdown *,
.feedback-panel .stMarkdown, .feedback-panel .stMarkdown * {
    color: #f5f4fc !important;
    font-size: 1.02rem !important;
    line-height: 1.75 !important;
}
.report-panel h1, .report-panel h2, .report-panel h3,
.feedback-panel h1, .feedback-panel h2, .feedback-panel h3 {
    color: #ffffff !important;
    font-size: 1.3rem !important;
}

.stApp {
    background: #0a0a14;
    background-image:
        radial-gradient(ellipse 70% 50% at 15% -10%, rgba(96,80,255,0.16) 0%, transparent 60%),
        radial-gradient(ellipse 60% 45% at 85% 110%, rgba(160,60,255,0.12) 0%, transparent 55%),
        radial-gradient(ellipse 50% 40% at 90% 0%, rgba(50,140,255,0.10) 0%, transparent 55%);
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem; max-width: 1300px; }

/* ── Hero ── */
.hero {
    text-align: center;
    padding: 2.5rem 0 2rem;
}
.hero-logo {
    display: inline-flex;
    align-items: center;
    gap: 0.6rem;
    background: linear-gradient(135deg, #5b6cff 0%, #a23cff 100%);
    border-radius: 14px;
    padding: 0.5rem 1.1rem;
    margin-bottom: 1.4rem;
    box-shadow: 0 0 30px rgba(120,80,255,0.4);
}
.hero-logo span {
    font-family: 'Sora', sans-serif;
    font-weight: 800;
    font-size: 1.1rem;
    color: #fff;
    letter-spacing: 0.04em;
}
.hero h1 {
    font-family: 'Sora', sans-serif;
    font-size: clamp(2.4rem, 5vw, 3.6rem);
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #f3f2fb;
    margin: 0 0 1rem;
}
.hero h1 .grad {
    background: linear-gradient(135deg, #5b9dff 0%, #a23cff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero-sub {
    font-size: 1.02rem;
    font-weight: 300;
    color: #9d9bb5;
    max-width: 560px;
    margin: 0 auto;
    line-height: 1.65;
}

.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(120,80,255,0.35), transparent);
    margin: 2rem 0;
}

/* ── Input label ── */
.input-card-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #8c6cff;
    font-weight: 500;
    margin-bottom: 0.5rem;
}

div[data-baseweb="input"] {
    background: #14121f !important;
    border-radius: 12px !important;
}
div[data-baseweb="base-input"] {
    background: #14121f !important;
}
.stTextInput > div > div > input,
div[data-baseweb="input"] input,
div[data-baseweb="base-input"] input {
    background: #14121f !important;
    border: 1px solid rgba(120,80,255,0.3) !important;
    border-radius: 12px !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.85rem 1.1rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput > div > div > input::placeholder,
div[data-baseweb="input"] input::placeholder {
    color: #8d8ba6 !important;
    -webkit-text-fill-color: #8d8ba6 !important;
    opacity: 1 !important;
}
.stTextInput > div > div > input:focus,
div[data-baseweb="input"] input:focus {
    border-color: #8c6cff !important;
    box-shadow: 0 0 0 3px rgba(140,108,255,0.18) !important;
}
.stTextInput > label {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.16em !important;
    text-transform: uppercase !important;
    color: #8c6cff !important;
    font-weight: 500 !important;
}

/* ── Glowing gradient button (MARS-style) ── */
.stButton > button {
    background: linear-gradient(135deg, #5b6cff 0%, #a23cff 100%) !important;
    color: #fff !important;
    font-family: 'Sora', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    letter-spacing: 0.02em !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.85rem 2.2rem !important;
    cursor: pointer !important;
    transition: transform 0.18s ease, box-shadow 0.25s ease, filter 0.2s ease !important;
    box-shadow:
        0 0 20px rgba(120,80,255,0.55),
        0 0 45px rgba(160,60,255,0.35),
        0 4px 18px rgba(0,0,0,0.4) !important;
    width: 100%;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    filter: brightness(1.08) !important;
    box-shadow:
        0 0 28px rgba(130,100,255,0.75),
        0 0 60px rgba(170,70,255,0.5),
        0 6px 22px rgba(0,0,0,0.45) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ── Download button (same glow treatment) ── */
.stDownloadButton > button {
    background: linear-gradient(135deg, #5b6cff 0%, #a23cff 100%) !important;
    color: #fff !important;
    font-family: 'Sora', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.02em !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.75rem 2rem !important;
    cursor: pointer !important;
    transition: transform 0.18s ease, box-shadow 0.25s ease, filter 0.2s ease !important;
    box-shadow:
        0 0 20px rgba(120,80,255,0.55),
        0 0 45px rgba(160,60,255,0.35),
        0 4px 18px rgba(0,0,0,0.4) !important;
}
.stDownloadButton > button:hover {
    transform: translateY(-2px) !important;
    filter: brightness(1.08) !important;
    box-shadow:
        0 0 28px rgba(130,100,255,0.75),
        0 0 60px rgba(170,70,255,0.5),
        0 6px 22px rgba(0,0,0,0.45) !important;
}
.stDownloadButton > button:active {
    transform: translateY(0) !important;
}

/* ── Top nav bar ── */
.topnav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.9rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.07);
    margin-bottom: 1.8rem;
}
.topnav-brand {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-family: 'Sora', sans-serif;
    font-weight: 800;
    font-size: 1.15rem;
    color: #f3f2fb;
}
.topnav-brand .badge {
    width: 30px; height: 30px;
    border-radius: 8px;
    background: linear-gradient(135deg, #5b6cff 0%, #a23cff 100%);
    display: flex; align-items: center; justify-content: center;
    font-size: 0.9rem;
    box-shadow: 0 0 16px rgba(120,80,255,0.5);
}
.topnav-right {
    display: flex;
    align-items: center;
    gap: 1.6rem;
    font-size: 0.85rem;
    color: #9d9bb5;
}

/* ── Live Activity feed (left column) ── */
.activity-feed-title {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 1rem;
    color: #f3f2fb;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 1rem;
}
.activity-item {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.7rem;
}
.activity-item-head {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.2rem;
}
.activity-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
}
.activity-dot.live { background: #3cd28c; box-shadow: 0 0 8px rgba(60,210,140,0.7); }
.activity-dot.idle { background: #54526a; }
.activity-name {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 0.85rem;
    color: #f3f2fb;
}
.activity-desc {
    font-size: 0.78rem;
    color: #8d8ba6;
    margin-bottom: 0.3rem;
}
.activity-time {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    color: #54526a;
}

/* ── Stage pipeline cards ── */
.stage-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 1.3rem 1.6rem;
    margin-bottom: 0.4rem;
    display: flex;
    align-items: center;
    gap: 1rem;
    transition: border-color 0.3s, background 0.3s;
}
.stage-card.active {
    border-color: rgba(120,80,255,0.5);
    background: rgba(120,80,255,0.08);
    box-shadow: 0 0 22px rgba(120,80,255,0.18);
}
.stage-card.done {
    border-color: rgba(60,210,140,0.35);
    background: rgba(60,210,140,0.04);
}
.stage-icon {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
    flex-shrink: 0;
    background: rgba(255,255,255,0.06);
}
.stage-card.active .stage-icon { background: linear-gradient(135deg, #5b6cff, #a23cff); }
.stage-card.done .stage-icon   { background: rgba(60,210,140,0.22); }
.stage-text { flex: 1; }
.stage-title {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 0.95rem;
    color: #f3f2fb;
    margin-bottom: 0.15rem;
}
.stage-card.done .stage-title { color: #d7d5e8; }
.stage-desc {
    font-size: 0.8rem;
    color: #8d8ba6;
}
.stage-status {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    flex-shrink: 0;
}
.status-waiting { color: #54526a; }
.status-running { color: #a78bff; }
.status-done     { color: #3cd28c; }
.stage-connector {
    text-align: center;
    color: #423f57;
    font-size: 0.9rem;
    margin: 0.1rem 0 0.5rem;
}

/* ── Stats sidebar ── */
.stat-box {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 1rem;
}
.stat-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #8d8ba6;
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.stat-value {
    font-family: 'Sora', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: #f3f2fb;
}
.stat-value.purple { color: #a78bff; }
.stat-value.green  { color: #3cd28c; }
.progress-track {
    height: 8px;
    border-radius: 6px;
    background: rgba(255,255,255,0.07);
    margin-top: 0.6rem;
    overflow: hidden;
}
.progress-fill {
    height: 100%;
    border-radius: 6px;
    background: linear-gradient(90deg, #5b6cff, #a23cff);
    transition: width 0.4s ease;
}
.stat-row {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    margin-bottom: 0.9rem;
}
.stat-row:last-child { margin-bottom: 0; }
.stat-chip {
    width: 34px; height: 34px;
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.95rem;
    flex-shrink: 0;
}
.stat-chip.blue  { background: rgba(60,140,255,0.22); }
.stat-chip.pink  { background: rgba(220,60,200,0.22); }
.stat-chip.green { background: rgba(60,210,140,0.22); }
.stat-row-label { font-size: 0.78rem; color: #8d8ba6; }
.stat-row-value { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.05rem; color: #f3f2fb; }

/* ── Result / report panels ── */
.result-panel {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 1.8rem 2rem;
    margin-top: 1rem;
    margin-bottom: 1.5rem;
}
.report-panel {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(120,80,255,0.25);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1rem;
    box-shadow: 0 0 30px rgba(120,80,255,0.08);
}
.feedback-panel {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(60,210,140,0.25);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1rem;
}
.panel-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
    padding-bottom: 0.7rem;
}
.panel-label.purple {
    color: #a78bff;
    border-bottom: 1px solid rgba(120,80,255,0.2);
}
.panel-label.green {
    color: #3cd28c;
    border-bottom: 1px solid rgba(60,210,140,0.2);
}
.result-content {
    font-size: 0.92rem;
    line-height: 1.8;
    color: #f3f2fb;
    white-space: pre-wrap;
}

.stSpinner > div { color: #a78bff !important; }

.section-heading {
    font-family: 'Sora', sans-serif;
    font-size: 1.25rem;
    font-weight: 700;
    color: #f3f2fb;
    margin: 0 0 1.2rem;
}

.notice {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: #54526a;
    text-align: center;
    margin-top: 3rem;
    letter-spacing: 0.08em;
}

.critic-section { margin-bottom: 1rem; }
.critic-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
    padding-bottom: 0.4rem;
}
.critic-label.score { color: #a78bff; font-size: 0.85rem; letter-spacing: 0.06em; }
.critic-body {
    font-size: 0.92rem;
    line-height: 1.75;
    color: #f3f2fb;
    white-space: pre-wrap;
}
.diag-row {
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    padding: 0.45rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}
.diag-success { color: #3cd28c; }
.diag-fail { color: #ff6b6b; }
.rank-row { margin-bottom: 0.9rem; }
.rank-head {
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    color: #a78bff;
    margin-bottom: 0.25rem;
}
.rank-url {
    font-size: 0.82rem;
    color: #8d8ba6;
    word-break: break-all;
}
.perf-table {
    font-family: 'DM Mono', monospace;
    font-size: 0.82rem;
    line-height: 1.8;
    color: #f3f2fb;
    white-space: pre-wrap;
}
"""


def apply_styles() -> None:
    st.markdown(f"<style>{CUSTOM_CSS}</style>", unsafe_allow_html=True)
