import pandas as pd

INPUT_PATH = "data/raw/pricing_data.csv"
OUTPUT_PATH = "data/processed/cleaned_pricing_data.csv"


def main():
    print("Loading raw data...")
    df = pd.read_csv(INPUT_PATH)

    # -------------------------
    # 1. Drop useless columns
    # -------------------------
    df = df.drop(columns=["Column 1", "Unnamed: 76", "s_currency_diy"], errors="ignore")

    # -------------------------
    # 2. Rename columns
    # -------------------------
    df = df.rename(columns={
        "s_price_diy": "price_diy",
        "s_price_competitor": "price_competitor",
        "s_title_diy": "diy_title",
        "s_title_competitor": "competitor_title",
        "s_vendor_competitor": "competitor_vendor"
    })

    # -------------------------
    # 3. Remove invalid prices
    # -------------------------
    df = df[
        (df["price_diy"] > 0) &
        (df["price_competitor"] > 0) &
        (df["price_index"] > 0)
    ]

    # -------------------------
    # 4. Remove extreme outliers
    # -------------------------
    df = df[
        (df["price_index"] >= 0.2) &
        (df["price_index"] <= 5)
    ]

    # -------------------------
    # 5. High confidence match
    # -------------------------
    df["is_high_confidence"] = (
        (df["matching_score"] >= 0.65) &
        (df["competitor_is_diy_vendor"] == 0)
    )

    # -------------------------
    # 6. Recommendation logic
    # -------------------------
    def get_recommendation(row):
        if not row["is_high_confidence"]:
            return "REVIEW_MATCH"

        pi = row["price_index"]

        if pi > 1.10:
            return "REPRICE_NOW"
        elif 1.03 < pi <= 1.10:
            return "MONITOR"
        elif 0.97 <= pi <= 1.03:
            return "OK"
        elif pi < 0.97:
            return "BELOW_MARKET"
        else:
            return "REVIEW"

    df["recommendation"] = df.apply(get_recommendation, axis=1)

    # -------------------------
    # 7. Price gap %
    # -------------------------
    df["price_gap_pct"] = df["price_index"] - 1

    print("Cleaned shape:", df.shape)

    # -------------------------
    # 8. Save
    # -------------------------
    df.to_csv(OUTPUT_PATH, index=False)
    print("Saved cleaned data to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()