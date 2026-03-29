import streamlit as st
import plotly.express as px
from utils.db import load_product_summary

st.title("Overview")
st.caption("High-level pricing patterns across the product portfolio")

df = load_product_summary().copy()

df["price_gap_pct"] = ((df["avg_price_index"] - 1) * 100).round(1)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Products", len(df))
col2.metric("Overpriced", int(df["overpriced_flag"].sum()))
col3.metric("Avg Price Index", f"{df['avg_price_index'].mean():.2f}")
col4.metric("Avg High-Confidence Matches", f"{df['high_conf_match_count'].mean():.1f}")

st.markdown("### Category Coverage")
category_df = (
    df.groupby("category", as_index=False)
    .agg(product_count=("product_id_diy", "count"))
    .sort_values("product_count", ascending=False)
)

fig_category = px.bar(
    category_df,
    x="category",
    y="product_count",
    title="Number of Products by Category"
)
st.plotly_chart(fig_category, width="stretch")

st.markdown("### Average Price Index by Category")
category_price_df = (
    df.groupby("category", as_index=False)
    .agg(avg_price_index=("avg_price_index", "mean"))
    .sort_values("avg_price_index", ascending=False)
)

fig_price = px.bar(
    category_price_df,
    x="category",
    y="avg_price_index",
    title="Average Price Index by Category"
)
st.plotly_chart(fig_price, width="stretch")

st.markdown("### Overpriced Share by Category")
overpriced_df = (
    df.groupby("category", as_index=False)
    .agg(
        total_products=("product_id_diy", "count"),
        overpriced_products=("overpriced_flag", "sum")
    )
)
overpriced_df["overpriced_ratio"] = (
    overpriced_df["overpriced_products"] / overpriced_df["total_products"]
).round(2)

fig_overpriced = px.bar(
    overpriced_df.sort_values("overpriced_ratio", ascending=False),
    x="category",
    y="overpriced_ratio",
    title="Share of Overpriced Products by Category"
)
st.plotly_chart(fig_overpriced, width="stretch")

st.markdown("### Top 15 Potentially Overpriced Products")
top_df = df.sort_values(
    ["avg_price_index", "high_conf_match_count"],
    ascending=[False, False]
).head(15)

st.dataframe(
    top_df[
        [
            "product_id_diy",
            "diy_title",
            "category",
            "our_price",
            "best_competitor_price",
            "avg_price_index",
            "price_gap_pct",
            "high_conf_match_count",
            "cheapest_competitor_vendor"
        ]
    ],
    width="stretch"
)