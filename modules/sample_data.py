"""
sample_data.py
──────────────
Generates 6 months of realistic Indian transaction data for demo/testing.
Seasonal patterns + random noise to make the forecasts interesting.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


TEMPLATES = {
    "Food":          ["Zomato Order", "Swiggy Delivery", "BigBasket Grocery",
                      "Blinkit Quick", "Local Restaurant", "Haldiram Snacks"],
    "Transport":     ["Uber Ride", "Ola Cab", "Rapido Auto", "IRCTC Booking",
                      "Petrol Pump HPCL", "FastTag Toll"],
    "Shopping":      ["Amazon Purchase", "Flipkart Order", "Myntra Fashion",
                      "Ajio Clothing", "Croma Electronics"],
    "Entertainment": ["Netflix Subscription", "Hotstar Premium", "BookMyShow Tickets",
                      "Spotify Premium", "PVR Cinemas"],
    "Health":        ["Apollo Pharmacy", "1mg Medicine", "Cult.fit Membership",
                      "Diagnostic Lab", "Medplus Pharmacy"],
    "Utilities":     ["Airtel Broadband", "Jio Recharge", "Electricity Bill BSES",
                      "Gas Cylinder LPG", "DTH Tata Sky"],
    "EMI / Rent":    ["Home Loan EMI HDFC", "Rent Transfer", "Car Loan SBI"],
    "Other":         ["ATM Withdrawal", "Bank Transfer", "Misc Payment"],
}

MONTHLY_BASE = {
    "Food":          7500,
    "Transport":     2800,
    "Shopping":      4500,
    "Entertainment": 1500,
    "Health":        1200,
    "Utilities":     2200,
    "EMI / Rent":    12000,
    "Other":         1500,
}


def generate_sample(months: int = 6, seed: int = 42) -> pd.DataFrame:
    np.random.seed(seed)
    rows = []
    end   = datetime.today().replace(day=1) - timedelta(days=1)
    start = (end - timedelta(days=months * 30)).replace(day=1)

    current = start
    while current <= end:
        for category, base in MONTHLY_BASE.items():
            # seasonal multiplier (slightly more spend in Dec/Jan)
            season = 1.0 + 0.15 * np.sin(2 * np.pi * current.month / 12)
            monthly_total = base * season * np.random.uniform(0.85, 1.2)

            n_txns = max(1, int(np.random.normal(
                loc={"EMI / Rent": 1, "Utilities": 2}.get(category, 6),
                scale=1
            )))

            amounts = np.random.dirichlet(np.ones(n_txns)) * monthly_total
            templates = TEMPLATES[category]

            for amt in amounts:
                day_offset = np.random.randint(0, 28)
                txn_date   = current.replace(day=1) + timedelta(days=day_offset)
                if txn_date > end:
                    txn_date = end

                rows.append({
                    "Date":        txn_date,
                    "Description": np.random.choice(templates),
                    "Amount":      round(max(10, amt), 2),
                })

        # advance one month
        if current.month == 12:
            current = current.replace(year=current.year + 1, month=1, day=1)
        else:
            current = current.replace(month=current.month + 1, day=1)

    df = pd.DataFrame(rows).sort_values("Date").reset_index(drop=True)
    return df