"""
anomaly.py
──────────
Detects unusual transactions using:
  1. Per-category Z-score (always available)
  2. Isolation Forest (if scikit-learn is installed)

Returns a filtered DataFrame of the top anomalies.
"""

import pandas as pd
import numpy as np


# ── Public API ────────────────────────────────────────────────────────────────

def detect_anomalies(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """
    Return up to `top_n` anomalous transactions sorted by severity.
    """
    if len(df) < 10:
        return pd.DataFrame()

    flagged = _zscore_anomalies(df)
    flagged = _isolation_forest(df, flagged)   # merges if sklearn available

    return flagged.drop_duplicates(subset=["Date", "Description", "Amount"]) \
                  .sort_values("Amount", ascending=False) \
                  .head(top_n)


# ── Detectors ─────────────────────────────────────────────────────────────────

def _zscore_anomalies(df: pd.DataFrame, threshold: float = 2.0) -> pd.DataFrame:
    """Flag transactions whose amount is >threshold std-devs above their category mean."""
    results = []
    for _, group in df.groupby("Category"):
        if len(group) < 3:
            continue
        mean, std = group["Amount"].mean(), group["Amount"].std()
        if std == 0:
            continue
        z = (group["Amount"] - mean) / std
        results.append(group[z > threshold])

    return pd.concat(results) if results else pd.DataFrame()


def _isolation_forest(df: pd.DataFrame, existing: pd.DataFrame) -> pd.DataFrame:
    """Supplement with Isolation Forest detections (if sklearn available)."""
    try:
        from sklearn.ensemble import IsolationForest
        clf   = IsolationForest(contamination=0.05, random_state=42)
        preds = clf.fit_predict(df[["Amount"]])
        iso   = df[preds == -1]
        return pd.concat([existing, iso])
    except ImportError:
        return existing