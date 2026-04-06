CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
    /* Pink palette — from image */
    --hot-pink:   #F72585;
    --rose:       #FE81D4;
    --blush:      #F9AECB;
    --petal:      #FAC8D8;
    --powder:     #FDE3EC;
    --cream:      #FFF4C2;

    /* Backgrounds */
    --bg:         #FFF6F9;
    --surface:    #FFFFFF;
    --surface2:   #FDE3EC;

    /* Text */
    --text:       #3D1A2E;
    --muted:      #B07090;
    --border:     rgba(247,37,133,0.15);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--bg) !important;
    color: var(--text);
}
.main { background: var(--bg) !important; }
.block-container { padding: 2rem 3rem; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #fff0f6 0%, #fde3ec 100%) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }
section[data-testid="stSidebar"] .stNumberInput input,
section[data-testid="stSidebar"] .stSlider { accent-color: var(--hot-pink); }

/* ── Header (FIXED for sidebar toggle) ── */
header {
    visibility: visible !important;
    background: transparent !important;
    box-shadow: none !important;
}

/* Ensure toggle button is visible */
button[kind="header"] {
    display: block !important;
    visibility: visible !important;
}

/* ── Header Banner ── */
.petalpocket-header {
    text-align: center;
    padding: 2.8rem 0 2rem;
    background: linear-gradient(135deg, #F72585 0%, #FE81D4 50%, #FFF4C2 100%);
    border-radius: 24px;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.petalpocket-header::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at 20% 50%, rgba(255,255,255,0.25) 0%, transparent 60%),
                radial-gradient(ellipse at 80% 50%, rgba(255,244,194,0.3) 0%, transparent 60%);
}
.petalpocket-title {
    font-family: 'Playfair Display', serif;
    font-size: 100px;
    font-weight: 900;
    color: #ffffff;
    text-shadow: 0 2px 20px rgba(247,37,133,0.4);
    margin: 0;
    letter-spacing: -1px;
    position: relative;
}
.petalpocket-sub {
    color: rgba(255,255,255,0.75);
    font-size: 0.65rem;
    margin-top: 0.5rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    position: relative;
}

/* ── KPI Cards ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin: 1.5rem 0;
}
.kpi-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 1.4rem 1.6rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 4px 20px rgba(247,37,133,0.06);
}
.kpi-card:nth-child(1) { border-top: 3px solid var(--hot-pink); }
.kpi-card:nth-child(2) { border-top: 3px solid var(--rose); }
.kpi-card:nth-child(3) { border-top: 3px solid var(--blush); }
.kpi-card:nth-child(4) { border-top: 3px solid var(--cream); }

.kpi-label {
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: var(--muted);
    margin-bottom: 0.5rem;
    font-weight: 600;
}
.kpi-value {
    font-family: 'Playfair Display', serif;
    font-size: 1.8rem;
    font-weight: 700;
    color: var(--text);
}
.kpi-delta     { font-size: 0.75rem; margin-top: 0.3rem; }
.kpi-delta.up  { color: var(--hot-pink); }
.kpi-delta.down{ color: #27ae60; }

/* ── Section titles ── */
.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--text);
    padding: 0.5rem 0;
    border-bottom: 2px solid var(--powder);
    margin-bottom: 1rem;
}

/* ── Anomaly cards ── */
.anomaly-card {
    background: linear-gradient(135deg, #fff0f6, #fde3ec);
    border: 1px solid rgba(247,37,133,0.25);
    border-left: 4px solid var(--hot-pink);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.6rem;
}
.anomaly-title  { color: var(--hot-pink); font-size: 0.85rem; font-weight: 600; }
.anomaly-detail { color: var(--muted); font-size: 0.75rem; margin-top: 0.3rem; line-height: 1.5; }

/* ── Insight cards ── */
.insight-card {
    background: linear-gradient(135deg, #fff6f9, #fde3ec);
    border: 1px solid rgba(254,129,212,0.3);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.6rem;
}
.insight-text { font-size: 0.85rem; line-height: 1.7; color: var(--text); }

/* ── Transaction cards ── */
.txn-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 2px 8px rgba(247,37,133,0.04);
}

/* ── Forecast banner ── */
.forecast-banner {
    background: linear-gradient(135deg, #fff0f6 0%, #fde3ec 50%, #fff4c2 100%);
    border: 1px solid rgba(247,37,133,0.2);
    border-radius: 20px;
    padding: 1.5rem 2rem;
    margin: 1rem 0;
}

/* ── Probability bars ── */
.prob-bar-wrap {
    background: var(--powder);
    border-radius: 100px;
    height: 8px;
    margin: 0.4rem 0;
    overflow: hidden;
}
.prob-bar-fill {
    height: 100%;
    border-radius: 100px;
}

/* ── Upload area ── */
.upload-section {
    background: linear-gradient(135deg, #fff6f9, #fde3ec);
    border: 2px dashed rgba(247,37,133,0.3);
    border-radius: 24px;
    padding: 3rem;
    text-align: center;
    margin: 2rem 0;
}

/* ── Streamlit widget overrides ── */
.stButton > button {
    background: linear-gradient(135deg, var(--hot-pink), var(--rose)) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.5rem !important;
    box-shadow: 0 4px 15px rgba(247,37,133,0.3) !important;
}
.stButton > button:hover {
    box-shadow: 0 6px 20px rgba(247,37,133,0.45) !important;
    transform: translateY(-1px);
}
.stCheckbox label { color: var(--text) !important; }
div[data-testid="stSelectbox"] label { color: var(--muted) !important; font-size: 0.8rem !important; }
.stSuccess { background: #fff0f6 !important; border-left: 4px solid var(--hot-pink) !important; }

/* ── Misc ── */
#MainMenu, footer { visibility: hidden; }
.stDeployButton { display: none; }

</style>
"""