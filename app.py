"""
app.py  ←  run with:  streamlit run app.py
───────
PetalPocket — Predictive Personal Finance Dashboard
Orchestrates all modules; contains no business logic itself.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "modules"))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np

# ── Local modules ──────────────────────────────────────────────────────────────
from modules.styles      import CUSTOM_CSS
from modules.categorizer import auto_categorize
from modules.forecaster  import forecast_spending
from modules.anomaly     import detect_anomalies
from modules.insights    import generate_insights, budget_breach_probability
from modules.sample_data import generate_sample


# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PetalPocket",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='padding:1rem 0'>
        <div style='font-family:Playfair Display,serif;font-size:1.5rem;font-weight:800;
             background:linear-gradient(135deg,#F72585,#FE81D4);
             -webkit-background-clip:text;-webkit-text-fill-color:transparent;'>
             🌸 PetalPocket
        </div>
        <div style='color:#B07090;font-size:0.68rem;letter-spacing:2px;margin-top:4px;'>
            YOUR MONEY, IN BLOOM
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**⚙️ Settings**")
    budget_total    = st.number_input("Monthly Budget (₹)", value=30000, step=1000)
    forecast_months = st.slider("Forecast Horizon (months)", 1, 6, 3)

    st.markdown("---")
    st.markdown("**📂 Category Budgets (₹)**")
    cat_budgets = {
        "Food":          st.number_input("Food",          value=8000,  step=500),
        "Transport":     st.number_input("Transport",     value=3000,  step=500),
        "Shopping":      st.number_input("Shopping",      value=5000,  step=500),
        "Entertainment": st.number_input("Entertainment", value=3000,  step=500),
        "Health":        st.number_input("Health",        value=2000,  step=500),
        "Utilities":     st.number_input("Utilities",     value=2000,  step=500),
        "EMI / Rent":    st.number_input("EMI / Rent",    value=10000, step=1000),
        "Other":         st.number_input("Other",         value=2000,  step=500),
    }

    st.markdown("---")
    use_sample = st.checkbox("📋 Use sample data (demo)", value=False)


# ══════════════════════════════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class='petalpocket-header'>
    <p class='petalpocket-title'>PetalPocket</p>
    <p class='petalpocket-sub'>Your Money, In Bloom</p>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# DATA LOADING
# ══════════════════════════════════════════════════════════════════════════════
df = None

if use_sample:
    df = generate_sample()
    st.success("✅ Sample data loaded — 6 months transactions")

else:
    st.markdown("""
    <div class='upload-section'>
        <div style='font-size:3rem;margin-bottom:1rem;'>📊</div>
        <div style='font-family:Syne,sans-serif;font-size:1.3rem;font-weight:700;margin-bottom:0.5rem;'>
            Upload Your Bank Statement
        </div>
        <div style='color:#6b6b80;font-size:0.85rem;'>
            CSV with Date, Description, Amount columns<br>
            Supports most Indian bank exports (HDFC, ICICI, SBI, Axis)
        </div>
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader("Upload CSV", type=["csv"], label_visibility="collapsed")

    if uploaded:
        raw  = pd.read_csv(uploaded)
        cols = raw.columns.tolist()
        st.markdown("**Map your columns:**")
        c1, c2, c3 = st.columns(3)
        date_col = c1.selectbox("Date",        cols)
        desc_col = c2.selectbox("Description", cols)
        amt_col  = c3.selectbox("Amount",       cols)

        if st.button("🚀 Analyse My Finances", width="stretch"):
            df = pd.DataFrame({
                "Date":        pd.to_datetime(raw[date_col], dayfirst=True, errors="coerce"),
                "Description": raw[desc_col].astype(str),
                "Amount":      pd.to_numeric(raw[amt_col], errors="coerce").abs(),
            }).dropna()


# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD  (only renders when data is loaded)
# ══════════════════════════════════════════════════════════════════════════════
if df is not None and len(df) > 0:

    # ── Preprocessing ──────────────────────────────────────────────────────────
    df = df[df["Amount"] > 0].copy()
    df["Date"]     = pd.to_datetime(df["Date"])
    df             = df.sort_values("Date")
    df["Category"] = df["Description"].apply(auto_categorize)
    df["Month"]    = df["Date"].dt.to_period("M").astype(str)
    df["DayOfWeek"]= df["Date"].dt.day_name()

    # ── KPI row ────────────────────────────────────────────────────────────────
    total_spent  = df["Amount"].sum()
    monthly_sums = df.groupby("Month")["Amount"].sum()
    this_month   = monthly_sums.iloc[-1]
    avg_monthly  = monthly_sums.mean()
    top_cat      = df.groupby("Category")["Amount"].sum().idxmax()
    delta_pct    = (this_month - avg_monthly) / avg_monthly * 100 if avg_monthly else 0

    st.markdown(f"""
    <div class='kpi-grid'>
        <div class='kpi-card'>
            <div class='kpi-label'>Total Analysed</div>
            <div class='kpi-value'>₹{total_spent:,.0f}</div>
            <div class='kpi-delta'>{len(df)} transactions</div>
        </div>
        <div class='kpi-card'>
            <div class='kpi-label'>This Month</div>
            <div class='kpi-value'>₹{this_month:,.0f}</div>
            <div class='kpi-delta {"up" if delta_pct>0 else "down"}'>
                {"▲" if delta_pct>0 else "▼"} {abs(delta_pct):.1f}% vs avg
            </div>
        </div>
        <div class='kpi-card'>
            <div class='kpi-label'>Monthly Average</div>
            <div class='kpi-value'>₹{avg_monthly:,.0f}</div>
            <div class='kpi-delta' style='color:#B07090;'>Budget: ₹{budget_total:,}</div>
        </div>
        <div class='kpi-card'>
            <div class='kpi-label'>Top Category</div>
            <div class='kpi-value' style='font-size:1.2rem'>{top_cat}</div>
            <div class='kpi-delta' style='color:#B07090;'>₹{df.groupby("Category")["Amount"].sum()[top_cat]:,.0f} total</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Row 1: Trend + Donut ────────────────────────────────────────────────────
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("<div class='section-title'>📈 Monthly Spending Trend</div>", unsafe_allow_html=True)
        monthly = monthly_sums.reset_index()
        monthly.columns = ["Month", "Amount"]
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=monthly["Month"], y=monthly["Amount"],
            mode="lines+markers",
            line=dict(color="#F72585", width=3),
            marker=dict(size=8, color="#F72585", line=dict(color="#fff", width=2)),
            fill="tozeroy", fillcolor="rgba(247,37,133,0.08)",
        ))
        fig_trend.add_hline(y=budget_total, line_dash="dot", line_color="#FE81D4",
                            annotation_text="Budget", annotation_font_color="#B07090")
        fig_trend.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="DM Sans", color="#B07090"),
            margin=dict(l=0, r=0, t=10, b=0), height=280, showlegend=False,
            xaxis=dict(gridcolor="rgba(247,37,133,0.06)"),
            yaxis=dict(gridcolor="rgba(247,37,133,0.06)"),
        )
        st.plotly_chart(fig_trend, width="stretch")

    with col2:
        st.markdown("<div class='section-title'>🗂️ By Category</div>", unsafe_allow_html=True)
        cat_totals = df.groupby("Category")["Amount"].sum().reset_index()
        COLORS = ["#F72585","#FE81D4","#F9AECB","#FAC8D8","#FDE3EC","#FFF4C2","#FBBFD4","#E9729D"]
        fig_donut = go.Figure(go.Pie(
            labels=cat_totals["Category"], values=cat_totals["Amount"],
            hole=0.65,
            marker=dict(colors=COLORS[:len(cat_totals)], line=dict(color="#FFF6F9", width=3)),
            textfont=dict(family="DM Sans", size=11),
            hovertemplate="<b>%{label}</b><br>₹%{value:,.0f} · %{percent}<extra></extra>",
        ))
        fig_donut.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", font=dict(family="DM Sans", color="#B07090"),
            margin=dict(l=0, r=0, t=10, b=0), height=280,
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=10)),
        )
        st.plotly_chart(fig_donut, width="stretch")

    # ── Row 2: Heatmap + Top transactions ──────────────────────────────────────
    col3, col4 = st.columns([3, 2])

    with col3:
        st.markdown("<div class='section-title'>🔥 Spending Heatmap</div>", unsafe_allow_html=True)
        hmap = df.groupby(["Month", "DayOfWeek"])["Amount"].sum().unstack(fill_value=0)
        day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        hmap = hmap.reindex(columns=[d for d in day_order if d in hmap.columns])
        fig_heat = go.Figure(go.Heatmap(
            z=hmap.values, x=hmap.columns, y=hmap.index,
            colorscale=[[0,"#FFF6F9"],[0.5,"#FE81D4"],[1,"#F72585"]],
            hovertemplate="<b>%{y}</b> — %{x}<br>₹%{z:,.0f}<extra></extra>",
            showscale=False,
        ))
        fig_heat.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="DM Sans", color="#B07090"),
            margin=dict(l=0, r=0, t=10, b=0), height=260,
        )
        st.plotly_chart(fig_heat, width="stretch")

    with col4:
        st.markdown("<div class='section-title'>💸 Top 5 Transactions</div>", unsafe_allow_html=True)
        for _, row in df.nlargest(5, "Amount").iterrows():
            st.markdown(f"""
            <div class='txn-card'>
                <div>
                    <div style='font-size:0.8rem;color:#3D1A2E;font-weight:500;'>{row['Description'][:30]}</div>
                    <div style='font-size:0.7rem;color:#B07090;margin-top:2px;'>
                        {row['Category']} · {row['Date'].strftime('%d %b')}
                    </div>
                </div>
                <div style='font-family:Playfair Display,serif;font-weight:700;color:#F72585;font-size:1rem;'>
                    ₹{row['Amount']:,.0f}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Forecast ────────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("<div class='section-title'>🔮 Predictive Spending Forecast</div>", unsafe_allow_html=True)

    with st.spinner("Running forecasting model…"):
        forecast_df, fig_forecast = forecast_spending(df, forecast_months)

    if forecast_df is not None:
        next_pred = forecast_df[forecast_df["ds"] > df["Date"].max()]["yhat"].head(30).sum()
        warn      = next_pred > budget_total
        st.markdown(f"""
        <div class='forecast-banner'>
            <div style='font-family:Playfair Display,serif;font-size:1.6rem;font-weight:700;color:#F72585;'>
                ₹{next_pred:,.0f}
            </div>
            <div style='color:#B07090;font-size:0.8rem;margin-top:4px;'>
                Predicted spend next month · Based on your historical patterns
            </div>
            <div style='margin-top:0.8rem;font-size:0.85rem;color:#3D1A2E;'>
                {"⚠️ Forecast exceeds your budget of ₹" + f"{budget_total:,}" if warn
                 else "✅ Forecast is within your monthly budget of ₹" + f"{budget_total:,}"}
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.plotly_chart(fig_forecast, width="stretch")

        # Category breach probabilities
        st.markdown("**Category-wise budget breach risk:**")
        cat_monthly = df.groupby(["Month","Category"])["Amount"].sum().unstack(fill_value=0)
        bc1, bc2    = st.columns(2)
        for i, (cat, budget) in enumerate(cat_budgets.items()):
            if cat not in cat_monthly.columns:
                continue
            vals  = cat_monthly[cat].values
            prob  = budget_breach_probability(vals, budget)
            color = "#F72585" if prob > 60 else "#FE81D4" if prob > 35 else "#27ae60"
            avg   = vals.mean()
            card  = f"""
            <div style='background:#fff6f9;border:1px solid rgba(247,37,133,0.12);
                 border-radius:12px;padding:1rem;margin-bottom:0.6rem;'>
                <div style='display:flex;justify-content:space-between;margin-bottom:6px;'>
                    <span style='font-size:0.8rem;color:#3D1A2E;font-weight:500;'>{cat}</span>
                    <span style='font-size:0.8rem;color:{color};font-weight:600;'>{prob:.0f}% breach risk</span>
                </div>
                <div class='prob-bar-wrap'>
                    <div class='prob-bar-fill' style='width:{min(prob,100):.0f}%;background:{color};'></div>
                </div>
                <div style='display:flex;justify-content:space-between;margin-top:4px;'>
                    <span style='font-size:0.7rem;color:#B07090;'>Avg ₹{avg:,.0f}</span>
                    <span style='font-size:0.7rem;color:#B07090;'>Budget ₹{budget:,}</span>
                </div>
            </div>"""
            (bc1 if i % 2 == 0 else bc2).markdown(card, unsafe_allow_html=True)

    # ── Anomalies ────────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("<div class='section-title'>🚨 Anomaly Detection</div>", unsafe_allow_html=True)
    anomalies = detect_anomalies(df)
    if len(anomalies):
        st.caption(f"Found **{len(anomalies)}** unusual transactions")
        ac1, ac2 = st.columns(2)
        for i, (_, row) in enumerate(anomalies.iterrows()):
            card = f"""
            <div class='anomaly-card'>
                <div class='anomaly-title'>⚡ {row['Description'][:40]}</div>
                <div class='anomaly-detail'>
                    ₹{row['Amount']:,.0f} · {row['Category']} · {row['Date'].strftime('%d %b %Y')}<br>
                    Significantly higher than your usual {row['Category']} spend
                </div>
            </div>"""
            (ac1 if i % 2 == 0 else ac2).markdown(card, unsafe_allow_html=True)
    else:
        st.info("✅ No anomalies found in your transaction history.")

    # ── Smart Insights ───────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("<div class='section-title'>💡 Smart Insights</div>", unsafe_allow_html=True)
    insights = generate_insights(df, budget_total, cat_budgets)
    ic1, ic2  = st.columns(2)
    for i, insight in enumerate(insights):
        (ic1 if i % 2 == 0 else ic2).markdown(
            f"<div class='insight-card'><div class='insight-text'>{insight}</div></div>",
            unsafe_allow_html=True
        )

    # ── Raw data viewer ──────────────────────────────────────────────────────────
    st.markdown("---")
    with st.expander("📋 All Transactions"):
        st.dataframe(
            df[["Date","Description","Category","Amount"]].sort_values("Date", ascending=False),
            width="stretch", height=400,
        )

else:
    st.markdown("""
    <div style='text-align:center;padding:4rem 0;'>
        <div style='font-size:4rem;margin-bottom:1rem;'>🌸</div>
        <div style='font-family:Playfair Display,serif;font-size:1.3rem;color:#3D1A2E;font-weight:700;margin-bottom:0.5rem;'>
            Upload a CSV or tick "Use sample data" in the sidebar
        </div>
        <div style='font-size:0.85rem;color:#B07090;'>
            Your full dashboard will appear here — forecasts, anomalies & insights included
        </div>
    </div>
    """, unsafe_allow_html=True)