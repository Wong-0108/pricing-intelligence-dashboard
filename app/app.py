import streamlit as st
from utils.db import load_product_summary

st.set_page_config(
    page_title="Calibrax Pricing Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Calibrax Pricing Intelligence Dashboard")
st.caption("AI-powered pricing intelligence prototype for merchandisers")

df = load_product_summary().copy()

total_products = len(df)
overpriced_products = int(df["overpriced_flag"].sum())
avg_price_index = df["avg_price_index"].mean()
avg_match_count = df["high_conf_match_count"].mean()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Products", f"{total_products}")
col2.metric("Overpriced Products", f"{overpriced_products}")
col3.metric("Avg Price Index", f"{avg_price_index:.2f}")
col4.metric("Avg High-Confidence Matches", f"{avg_match_count:.1f}")

st.markdown("### What this prototype does")
st.write(
    """
    This dashboard helps merchandisers quickly identify products that may be overpriced,
    compare them against competitor matches, and prioritize pricing review using confidence-aware recommendations.
    """
)

st.markdown("### Quick Preview: Highest Price Index Products")
preview_df = df.sort_values(
    ["avg_price_index", "high_conf_match_count"],
    ascending=[False, False]
).head(10)

st.dataframe(
    preview_df[
        [
            "product_id_diy",
            "diy_title",
            "category",
            "our_price",
            "best_competitor_price",
            "avg_price_index",
            "high_conf_match_count",
            "cheapest_competitor_vendor"
        ]
    ],
    width="stretch"
)

st.info("Use the sidebar pages to explore Overview, Action Center, and Product Detail.")