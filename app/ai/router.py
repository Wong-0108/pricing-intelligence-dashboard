import re
from utils.db import load_product_summary


def extract_category(question: str):
    df = load_product_summary()
    categories = [c for c in df["category"].dropna().unique().tolist() if str(c).strip()]

    q = question.lower()
    for category in categories:
        if category.lower() in q:
            return category
    return None


def extract_product_keyword(question: str):
    q = question.strip()

    patterns = [
        r"why is (.+) flagged",
        r"explain (.+)",
        r"tell me about (.+)",
        r"show details for (.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, q, re.IGNORECASE)
        if match:
            return match.group(1).strip(" ?")

    return None


def route_question(question: str):
    q = question.lower()
    category = extract_category(question)
    product_keyword = extract_product_keyword(question)

    if "cheapest competitor" in q or "usually cheapest" in q:
        return {
            "intent": "competitor_analysis",
            "category": category,
            "product_keyword": None,
        }

    if ("overpriced" in q or "repricing" in q or "need pricing attention" in q) and category:
        return {
            "intent": "category_analysis",
            "category": category,
            "product_keyword": None,
        }

    if "summarize" in q and category:
        return {
            "intent": "category_analysis",
            "category": category,
            "product_keyword": None,
        }

    if "overpriced" in q or "repricing" in q or "need pricing attention" in q:
        return {
            "intent": "top_overpriced",
            "category": None,
            "product_keyword": None,
        }

    if product_keyword:
        return {
            "intent": "product_explanation",
            "category": None,
            "product_keyword": product_keyword,
        }

    return {
        "intent": "fallback",
        "category": category,
        "product_keyword": None,
    }