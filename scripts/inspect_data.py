import pandas as pd

FILE_PATH = "data/raw/pricing_data.csv"


def main():
    print("Loading data...")
    df = pd.read_csv(FILE_PATH)

    print("\n========== BASIC INFO ==========")
    print(f"Shape: {df.shape}")
    print("\nColumns:")
    print(df.columns.tolist())

    print("\n========== DATA TYPES ==========")
    print(df.dtypes)

    print("\n========== SAMPLE DATA ==========")
    print(df.head(5))

    print("\n========== MISSING VALUES ==========")
    missing = df.isnull().sum().sort_values(ascending=False)
    print(missing.head(20))

    print("\n========== UNIQUE COUNTS ==========")
    for col in [
        "product_id_diy",
        "competitor_vendor",
        "product_type",
        "category"
    ]:
        if col in df.columns:
            print(f"\n{col}: {df[col].nunique()} unique values")

    print("\n========== NUMERIC SUMMARY ==========")
    numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns
    print(df[numeric_cols].describe())

    print("\n========== KEY PRICE FIELDS SAMPLE ==========")
    price_cols = [
        "price_diy",
        "price_competitor",
        "price_index",
        "normalised_price_index",
        "price_per_unit_diy",
        "price_per_unit_competitor"
    ]

    for col in price_cols:
        if col in df.columns:
            print(f"\n{col} sample:")
            print(df[col].dropna().head(5))


if __name__ == "__main__":
    main()