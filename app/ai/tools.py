import pandas as pd
from utils.db import load_product_summary, load_product_detail


def get_top_overpriced_products(category: str | None = None, limit: int = 10):
    df = load_product_summary().copy()

    if category:
        df = df[df["category"].fillna("").str.lower() == category.lower()]

    if df.empty:
        return pd.DataFrame()

    df["price_gap_pct"] = ((df["avg_price_index"] - 1) * 100).round(1)

    result = df.sort_values(
        ["avg_price_index", "high_conf_match_count"],
        ascending=[False, False]
    ).head(limit)

    return result[
        [
            "product_id_diy",
            "diy_title",
            "category",
            "our_price",
            "best_competitor_price",
            "avg_price_index",
            "price_gap_pct",
            "high_conf_match_count",
            "cheapest_competitor_vendor",
            "overpriced_flag",
        ]
    ]


def get_cheapest_competitor_vendors(limit: int = 10):
    df = load_product_summary().copy()

    if df.empty:
        return pd.DataFrame()

    result = (
        df.groupby("cheapest_competitor_vendor", dropna=False)
        .agg(
            product_count=("product_id_diy", "count"),
            avg_price_index=("avg_price_index", "mean"),
        )
        .reset_index()
        .rename(columns={"cheapest_competitor_vendor": "competitor_vendor"})
        .sort_values(["product_count", "avg_price_index"], ascending=[False, True])
        .head(limit)
    )

    result["avg_price_index"] = result["avg_price_index"].round(2)
    return result


def get_category_summary(category: str):
    df = load_product_summary().copy()
    df = df[df["category"].fillna("").str.lower() == category.lower()]

    if df.empty:
        return None, pd.DataFrame()

    df["price_gap_pct"] = ((df["avg_price_index"] - 1) * 100).round(1)

    summary = {
        "category": category,
        "product_count": int(len(df)),
        "overpriced_count": int(df["overpriced_flag"].sum()),
        "avg_price_index": round(float(df["avg_price_index"].mean()), 2),
        "avg_high_conf_matches": round(float(df["high_conf_match_count"].mean()), 1),
    }

    top_items = df.sort_values(
        ["avg_price_index", "high_conf_match_count"],
        ascending=[False, False]
    ).head(10)[
        [
            "product_id_diy",
            "diy_title",
            "our_price",
            "best_competitor_price",
            "avg_price_index",
            "high_conf_match_count",
            "cheapest_competitor_vendor",
        ]
    ]

    return summary, top_items


def search_products(keyword: str, limit: int = 10):
    df = load_product_summary().copy()

    if not keyword:
        return pd.DataFrame()

    mask = df["diy_title"].fillna("").str.contains(keyword, case=False, na=False)
    result = df[mask].copy()

    if result.empty:
        return pd.DataFrame()

    result["price_gap_pct"] = ((result["avg_price_index"] - 1) * 100).round(1)

    return result.sort_values(
        ["avg_price_index", "high_conf_match_count"],
        ascending=[False, False]
    ).head(limit)[
        [
            "product_id_diy",
            "diy_title",
            "category",
            "our_price",
            "best_competitor_price",
            "avg_price_index",
            "price_gap_pct",
            "high_conf_match_count",
            "cheapest_competitor_vendor",
        ]
    ]


def get_product_explanation(product_keyword: str):
    matches = search_products(product_keyword, limit=1)

    if matches.empty:
        return None, pd.DataFrame()

    product_id = str(matches.iloc[0]["product_id_diy"])
    summary_row = matches.iloc[0].to_dict()
    detail_df = load_product_detail(product_id).copy()

    high_conf_df = detail_df[detail_df["is_high_confidence"] == 1].copy()
    high_conf_df["price_gap_pct"] = ((high_conf_df["price_index"] - 1) * 100).round(1)

    table = high_conf_df.sort_values("price_competitor", ascending=True)[
        [
            "competitor_vendor",
            "competitor_title",
            "price_competitor",
            "price_index",
            "price_gap_pct",
            "matching_score",
            "recommendation",
        ]
    ].head(10)

    return summary_row, table