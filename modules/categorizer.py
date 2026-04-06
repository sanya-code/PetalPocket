"""
categorizer.py
──────────────
Auto-tags each transaction description with a spending category
using keyword matching rules (no ML needed — fast & transparent).
"""

RULES = {
    "Food": [
        "zomato", "swiggy", "mcdonald", "domino", "kfc", "pizza", "burger",
        "restaurant", "cafe", "biryani", "dining", "food", "blinkit", "zepto",
        "instamart", "grocery", "bigbasket", "grofers", "milk", "bakery",
        "haldiram", "starbucks", "chai", "dhaba", "kitchen", "snack", "eat",
    ],
    "Transport": [
        "uber", "ola", "rapido", "auto", "taxi", "cab", "petrol", "fuel",
        "diesel", "irctc", "railway", "train", "bus", "metro", "flight",
        "indigo", "spicejet", "airindia", "vistara", "makemytrip", "redbus",
        "yatra", "parking", "toll", "fastag",
    ],
    "Shopping": [
        "amazon", "flipkart", "myntra", "ajio", "nykaa", "meesho", "snapdeal",
        "shopping", "cloth", "fashion", "shoe", "apparel", "mall", "store",
        "decathlon", "ikea", "croma", "reliance digital", "vijay sales",
    ],
    "Entertainment": [
        "netflix", "hotstar", "prime video", "spotify", "youtube", "gaana",
        "jiocinema", "zee5", "sonyliv", "bookmyshow", "pvr", "inox", "cinema",
        "movie", "game", "steam", "play store", "app store", "ott", "concert",
    ],
    "Health": [
        "pharmacy", "medical", "doctor", "hospital", "clinic", "apollo",
        "medplus", "1mg", "netmeds", "pharmeasy", "healthkart", "gym",
        "cult.fit", "yoga", "fitness", "lab", "diagnostic", "dental", "optical",
    ],
    "Utilities": [
        "electricity", "wifi", "broadband", "jio", "airtel", "bsnl", "vodafone",
        "recharge", "mobile", "dth", "tata sky", "dish tv", "water bill",
        "gas", "lpg", "cylinder", "maintenance", "society",
    ],
    "EMI / Rent": [
        "emi", "loan", "rent", "mortgage", "home loan", "car loan",
        "personal loan", "repay", "installment", "equated",
    ],
}


def auto_categorize(description: str) -> str:
    """Return the category for a single transaction description string."""
    desc = str(description).lower()
    for category, keywords in RULES.items():
        for kw in keywords:
            if kw in desc:
                return category
    return "Other"