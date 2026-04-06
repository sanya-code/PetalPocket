"""
insights.py
───────────
Two responsibilities:
  1. budget_breach_probability() — stats-based % chance of exceeding a budget
  2. generate_insights()         — human-readable financial observations
"""

import numpy as np
import pandas as pd
from typing import Dict, List


# ── Public API ────────────────────────────────────────────────────────────────

def budget_breach_probability(monthly_values: np.ndarray, budget: float) -> float:
    """
    Probability (0–100) that next month's spend will exceed `budget`,
    modelled as a Gaussian distribution from historical data.
    """
    if len(monthly_values) < 2 or budget <= 0:
        return 0.0
    mean = np.mean(monthly_values)
    std  = np.std(monthly_values) + 1e-6
    try:
        from scipy.stats import norm
        prob = (1 - norm.cdf(budget, loc=mean, scale=std)) * 100
    except ImportError:
        # Simple fallback: linear interpolation
        prob = float(np.clip((mean / budget) * 50, 0, 100))
    return float(np.clip(prob, 0, 100))


def generate_insights(
    df: pd.DataFrame,
    budget_total: float,
    cat_budgets: Dict[str, float],
) -> List[str]:
    """
    Return a list of actionable insight strings based on spending data.
    """
    insights = []
    monthly     = df.groupby("Month")["Amount"].sum()
    cat_monthly = df.groupby(["Month", "Category"])["Amount"].sum().unstack(fill_value=0)
    cat_totals  = df.groupby("Category")["Amount"].sum()

    insights += _overall_budget_insight(monthly, budget_total)
    insights += _growth_insight(cat_monthly)
    insights += _weekend_insight(df)
    insights += _top_category_insight(cat_totals, budget_total)
    insights += _consistency_insight(monthly)
    insights += _savings_insight(monthly, budget_total)

    return insights[:8]   # cap at 8 cards


# ── Individual insight generators ─────────────────────────────────────────────

def _overall_budget_insight(monthly, budget_total):
    if len(monthly) < 1:
        return []
    last = monthly.iloc[-1]
    avg  = monthly.mean()
    if last > budget_total:
        over = last - budget_total
        return [f"🔴 You exceeded your monthly budget by ₹{over:,.0f} last month. "
                f"That's {(over/budget_total*100):.0f}% over limit — time to review discretionary spends."]
    elif last > avg * 1.15:
        return [f"📈 Last month (₹{last:,.0f}) was {((last/avg-1)*100):.0f}% above your personal average. "
                f"No budget breach, but the trend is worth watching."]
    return [f"✅ Last month's spend of ₹{last:,.0f} is healthy — below your average of ₹{avg:,.0f}."]


def _growth_insight(cat_monthly):
    if len(cat_monthly) < 2:
        return []
    prev, last = cat_monthly.iloc[-2], cat_monthly.iloc[-1]
    growth = ((last - prev) / (prev + 1) * 100)
    top    = growth.idxmax()
    val    = growth.max()
    if val > 20:
        return [f"📊 **{top}** spending jumped {val:.0f}% last month vs the month before. "
                f"Check if this was a one-off or a new habit forming."]
    return []


def _weekend_insight(df):
    df = df.copy()
    df["IsWeekend"] = df["Date"].dt.dayofweek >= 5
    wknd  = df[df["IsWeekend"]]["Amount"].mean()
    wkday = df[~df["IsWeekend"]]["Amount"].mean()
    if wkday and wknd > wkday * 1.3:
        ratio = wknd / wkday
        return [f"🏖️ You spend {ratio:.1f}× more on weekends than weekdays on average. "
                f"Weekend leisure is a key lever if you want to cut back."]
    return []


def _top_category_insight(cat_totals, budget_total):
    if cat_totals.empty:
        return []
    top  = cat_totals.idxmax()
    pct  = cat_totals.max() / cat_totals.sum() * 100
    return [f"🏆 **{top}** is your biggest expense category at {pct:.0f}% of total spend. "
            f"Small reductions here will have the biggest absolute impact."]


def _consistency_insight(monthly):
    if len(monthly) < 3:
        return []
    cv = monthly.std() / monthly.mean()   # coefficient of variation
    if cv > 0.3:
        return [f"📉 Your monthly spending is quite variable (CV={cv:.2f}). "
                f"Irregular spikes make budgeting harder — try setting weekly limits."]
    return [f"🎯 Your monthly spending is very consistent (CV={cv:.2f}). "
            f"This makes forecasting reliable and budgeting easier."]


def _savings_insight(monthly, budget_total):
    if not budget_total or len(monthly) < 1:
        return []
    avg      = monthly.mean()
    saved    = budget_total - avg
    annually = saved * 12
    if saved > 0:
        return [f"💰 On average you save ₹{saved:,.0f}/month vs your budget. "
                f"That's ₹{annually:,.0f} a year — consider a SIP or recurring deposit!"]
    return [f"⚠️ On average you're over budget by ₹{abs(saved):,.0f}/month. "
            f"Projected annual overrun: ₹{abs(annually):,.0f}."]