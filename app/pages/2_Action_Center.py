import streamlit as st
import pandas as pd
from utils.db import load_product_summary

st.title("Action Center")
st.caption("Prioritize products that may require pricing review")

df = load_product_summary().copy()

# -------------------------
# Derived fields
# -------------------------
df["price_gap_pct"] = (df["avg_price_index"] - 1) * 100

def get_recommendation(avg_price_index, high_conf_match_count):
    if high_conf_match_count == 0:
        return "REVIEW_MATCH"
    if avg_price_index > 1.10:
        return "REPRICE_NOW"
    elif 1.03 < avg_price_index <= 1.10:
        return "MONITOR"
    elif 0.97 <= avg_price_index <= 1.03:
        return "OK"
    else:
        return "BELOW_MARKET"

df["recommendation"] = df.apply(
    lambda row: get_recommendation(row["avg_price_index"], row["high_conf_match_count"]),
    axis=1
)

priority_order = {
    "REPRICE_NOW": 1,
    "MONITOR": 2,
    "OK": 3,
    "BELOW_MARKET": 4,
    "REVIEW_MATCH": 5
}
df["priority_rank"] = df["recommendation"].map(priority_order)

# -------------------------
# Sidebar filters
# -------------------------
st.sidebar.header("Filters")

selected_categories = st.sidebar.multiselect(
    "Category",
    options=sorted(df["category"].dropna().unique()),
    default=[]
)

selected_recommendations = st.sidebar.multiselect(
    "Recommendation",
    options=["REPRICE_NOW", "MONITOR", "OK", "BELOW_MARKET", "REVIEW_MATCH"],
    default=["REPRICE_NOW", "MONITOR", "OK", "BELOW_MARKET", "REVIEW_MATCH"]
)

min_price_index = st.sidebar.slider(
    "Minimum Avg Price Index",
    min_value=0.0,
    max_value=float(max(df["avg_price_index"].max(), 2.0)),
    value=0.0,
    step=0.05
)

min_match_count = st.sidebar.slider(
    "Minimum High Confidence Match Count",
    min_value=0,
    max_value=int(df["high_conf_match_count"].max()),
    value=1
)

show_only_overpriced = st.sidebar.checkbox("Only Overpriced Products", value=False)

# -------------------------
# Filtering
# -------------------------
filtered_df = df.copy()

if selected_categories:
    filtered_df = filtered_df[filtered_df["category"].isin(selected_categories)]

filtered_df = filtered_df[filtered_df["recommendation"].isin(selected_recommendations)]

filtered_df = filtered_df[
    (filtered_df["avg_price_index"] >= min_price_index) &
    (filtered_df["high_conf_match_count"] >= min_match_count)
]

if show_only_overpriced:
    filtered_df = filtered_df[filtered_df["overpriced_flag"] == 1]

filtered_df = filtered_df.sort_values(
    ["priority_rank", "price_gap_pct", "high_conf_match_count"],
    ascending=[True, False, False]
)

# -------------------------
# Top action items
# -------------------------
st.markdown("### Top Action Items")

top_actions = filtered_df[filtered_df["recommendation"].isin(["REPRICE_NOW", "MONITOR"])].head(10)

if len(top_actions) > 0:
    st.dataframe(
        top_actions[
            [
                "product_id_diy",
                "diy_title",
                "category",
                "our_price",
                "best_competitor_price",
                "avg_price_index",
                "price_gap_pct",
                "high_conf_match_count",
                "recommendation"
            ]
        ],
        width="stretch"
    )
else:
    st.info("No action items match the current filters.")

# -------------------------
# Full prioritized table
# -------------------------
st.markdown("### Prioritized Product List")

display_df = filtered_df[
    [
        "product_id_diy",
        "diy_title",
        "category",
        "product_type",
        "our_price",
        "best_competitor_price",
        "avg_price_index",
        "price_gap_pct",
        "high_conf_match_count",
        "cheapest_competitor_vendor",
        "recommendation"
    ]
].copy()

display_df["avg_price_index"] = display_df["avg_price_index"].round(2)
display_df["price_gap_pct"] = display_df["price_gap_pct"].round(1)

def highlight_recommendation(row):
    rec = row["recommendation"]
    if rec == "REPRICE_NOW":
        return ["background-color: #ffe5e5"] * len(row)
    elif rec == "MONITOR":
        return ["background-color: #fff4cc"] * len(row)
    elif rec == "OK":
        return ["background-color: #e8f5e9"] * len(row)
    elif rec == "BELOW_MARKET":
        return ["background-color: #e3f2fd"] * len(row)
    else:
        return [""] * len(row)

styled_df = display_df.style.apply(highlight_recommendation, axis=1)

st.dataframe(styled_df, width="stretch")

st.markdown(f"Showing **{len(display_df)}** products")

# -------------------------
# Summary insight
# -------------------------
reprice_count = (filtered_df["recommendation"] == "REPRICE_NOW").sum()
monitor_count = (filtered_df["recommendation"] == "MONITOR").sum()

st.markdown("### Summary")
st.write(
    f"There are **{reprice_count}** products flagged as **REPRICE_NOW** "
    f"and **{monitor_count}** products flagged as **MONITOR** "
    f"under the current filter settings."
)