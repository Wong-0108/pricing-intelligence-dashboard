import sqlite3
import pandas as pd

CLEAN_DATA_PATH = "data/processed/cleaned_pricing_data.csv"
DB_PATH = "pricing_intelligence.db"


def main():
    print("Loading cleaned data...")
    df = pd.read_csv(CLEAN_DATA_PATH)

    conn = sqlite3.connect(DB_PATH)

    print("Creating tables...")
    with open("sql/schema.sql", "r") as f:
        conn.executescript(f.read())

    print("Inserting competitor_matches...")

    match_cols = [
        "product_id_diy",
        "diy_title",
        "category",
        "product_type",
        "price_diy",
        "price_competitor",
        "competitor_title",
        "competitor_vendor",
        "matching_score",
        "price_index",
        "normalised_price_index",
        "is_high_confidence",
        "recommendation",
        "price_gap_pct"
    ]

    df[match_cols].to_sql("competitor_matches", conn, if_exists="replace", index=False)

    print("Building product_summary...")

    # Only use high confidence matches
    df_hc = df[df["is_high_confidence"] == True]

    summary = df_hc.groupby("product_id_diy").agg(
        diy_title=("diy_title", "first"),
        category=("category", "first"),
        product_type=("product_type", "first"),
        our_price=("price_diy", "first"),
        match_count=("product_id_diy", "count"),
        avg_price_index=("price_index", "mean"),
        min_price_index=("price_index", "min"),
        max_price_index=("price_index", "max"),
        best_competitor_price=("price_competitor", "min"),
    ).reset_index()

    # Cheapest competitor vendor
    cheapest_vendor = df_hc.loc[
        df_hc.groupby("product_id_diy")["price_competitor"].idxmin(),
        ["product_id_diy", "competitor_vendor"]
    ]

    summary = summary.merge(cheapest_vendor, on="product_id_diy", how="left")
    summary = summary.rename(columns={
        "competitor_vendor": "cheapest_competitor_vendor"
    })

    # High confidence match count
    hc_counts = df.groupby("product_id_diy")["is_high_confidence"].sum().reset_index()
    hc_counts = hc_counts.rename(columns={"is_high_confidence": "high_conf_match_count"})

    summary = summary.merge(hc_counts, on="product_id_diy", how="left")

    # Overpriced flag
    summary["overpriced_flag"] = (summary["avg_price_index"] > 1.10).astype(int)

    summary.to_sql("product_summary", conn, if_exists="replace", index=False)

    conn.close()

    print("Database built successfully:", DB_PATH)


if __name__ == "__main__":
    main()