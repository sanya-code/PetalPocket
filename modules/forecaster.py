"""
forecaster.py
─────────────
Uses Facebook Prophet to predict future daily spending.
Falls back to rolling-mean if Prophet isn't installed.
Returns a (forecast_df, plotly_figure) tuple.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go


# ── Public API ────────────────────────────────────────────────────────────────

def forecast_spending(df: pd.DataFrame, months: int = 3):
    """
    Forecast total daily spending `months` ahead.
    Returns (forecast_df, fig) or (None, None) if not enough data.
    """
    daily = _aggregate_daily(df)
    if len(daily) < 10:
        return None, None

    try:
        return _prophet_forecast(daily, months)
    except ImportError:
        return _fallback_forecast(daily, months)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _aggregate_daily(df):
    daily = df.groupby("Date")["Amount"].sum().reset_index()
    daily.columns = ["ds", "y"]
    return daily.sort_values("ds")


def _prophet_forecast(daily, months):
    from prophet import Prophet

    model = Prophet(
        weekly_seasonality=True,
        yearly_seasonality=False,
        daily_seasonality=False,
        changepoint_prior_scale=0.1,
        interval_width=0.80,
    )
    model.fit(daily)

    future   = model.make_future_dataframe(periods=months * 30)
    forecast = model.predict(future)
    forecast[["yhat", "yhat_lower", "yhat_upper"]] = (
        forecast[["yhat", "yhat_lower", "yhat_upper"]].clip(lower=0)
    )
    return forecast, _build_figure(daily, forecast)


def _fallback_forecast(daily, months):
    window = min(30, len(daily))
    mean   = daily["y"].rolling(window).mean().iloc[-1]
    std    = daily["y"].rolling(window).std().iloc[-1] or 0

    future_dates = pd.date_range(
        start=daily["ds"].max() + pd.Timedelta(days=1),
        periods=months * 30,
    )
    noise    = np.random.normal(0, std * 0.1, len(future_dates))
    forecast = pd.DataFrame({
        "ds":         future_dates,
        "yhat":       np.clip(mean + noise, 0, None),
        "yhat_lower": np.clip(mean - std * 0.5 + noise, 0, None),
        "yhat_upper": mean + std * 0.5 + noise,
    })
    full = pd.concat([
        daily.rename(columns={"y": "yhat"}).assign(
            yhat_lower=lambda x: x["yhat"] * 0.8,
            yhat_upper=lambda x: x["yhat"] * 1.2,
        ),
        forecast,
    ])
    return forecast, _build_figure(daily, full)


def _build_figure(daily, forecast):
    future = forecast["ds"] > daily["ds"].max()
    fig    = go.Figure()

    # Confidence band (future)
    fig.add_trace(go.Scatter(
        x=pd.concat([forecast[future]["ds"], forecast[future]["ds"][::-1]]),
        y=pd.concat([forecast[future]["yhat_upper"], forecast[future]["yhat_lower"][::-1]]),
        fill="toself", fillcolor="rgba(254,129,212,0.12)",
        line=dict(color="rgba(0,0,0,0)"), name="80% Confidence",
    ))

    # Confidence band (historical)
    fig.add_trace(go.Scatter(
        x=pd.concat([forecast[~future]["ds"], forecast[~future]["ds"][::-1]]),
        y=pd.concat([forecast[~future]["yhat_upper"], forecast[~future]["yhat_lower"][::-1]]),
        fill="toself", fillcolor="rgba(247,37,133,0.05)",
        line=dict(color="rgba(0,0,0,0)"), showlegend=False,
    ))

    # Actual
    fig.add_trace(go.Scatter(
        x=daily["ds"], y=daily["y"],
        mode="lines", line=dict(color="#F72585", width=2), name="Actual",
    ))

    # Forecast
    fig.add_trace(go.Scatter(
        x=forecast[future]["ds"], y=forecast[future]["yhat"],
        mode="lines", line=dict(color="#FE81D4", width=2.5, dash="dot"),
        name="Forecast",
    ))

    fig.add_vline(
    x=daily["ds"].max().timestamp() * 1000,
    line_dash="dash",
    line_color="rgba(247,37,133,0.2)",
    annotation_text="Today", annotation_font_color="#B07090",
)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#B07090"),
        margin=dict(l=0, r=0, t=10, b=0), height=320,
        hovermode="x unified",
        xaxis=dict(gridcolor="rgba(247,37,133,0.06)"),
        yaxis=dict(gridcolor="rgba(247,37,133,0.06)", title="Daily Spend (₹)"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
    )
    return fig