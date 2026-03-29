import streamlit as st
import plotly.express as px
from utils.db import load_product_summary, load_product_detail

st.title("Product Detail")
st.caption("Inspect competitor matches and pricing context for a selected product")

summary_df = load_product_summary().copy()

product_options = summary_df[["product_id_diy", "diy_title"]].copy()
product_options["label"] = (
    product_options["product_id_diy"].astype(str) + " - " + product_options["diy_title"]
)

selected_label = st.selectbox("Select a Product", product_options["label"].tolist())
selected_product_id = selected_label.split(" - ")[0]

product_summary = summary_df[
    summary_df["product_id_diy"].astype(str) == selected_product_id
].iloc[0]

detail_df = load_product_detail(selected_product_id).copy()

# -------------------------
# Derived fields
# -------------------------
detail_df["confidence_label"] = detail_df["is_high_confidence"].apply(
    lambda x: "High Confidence" if x == 1 else "Low Confidence"
)

detail_df["price_gap_pct"] = ((detail_df["price_index"] - 1) * 100).round(1)

# Recommendation summary for selected product
def get_product_recommendation(avg_price_index, high_conf_match_count):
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

product_recommendation = get_product_recommendation(
    product_summary["avg_price_index"],
    product_summary["high_conf_match_count"]
)

# -------------------------
# Header metrics
# -------------------------
st.markdown("### Product Summary")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Our Price", f"{product_summary['our_price']:.2f}")
col2.metric("Avg Price Index", f"{product_summary['avg_price_index']:.2f}")
col3.metric("Best Competitor Price", f"{product_summary['best_competitor_price']:.2f}")
col4.metric("High Confidence Matches", int(product_summary["high_conf_match_count"]))
col5.metric("Recommendation", product_recommendation)

st.write(f"**Title:** {product_summary['diy_title']}")
st.write(f"**Category:** {product_summary['category']}")
st.write(f"**Product Type:** {product_summary['product_type']}")
st.write(f"**Cheapest Competitor Vendor:** {product_summary['cheapest_competitor_vendor']}")

gap_pct = (product_summary["avg_price_index"] - 1) * 100
st.write(
    f"**Pricing Insight:** On average, this product is "
    f"**{gap_pct:.1f}%** {'above' if gap_pct >= 0 else 'below'} "
    f"the matched competitor price benchmark."
)

# -------------------------
# High confidence section
# -------------------------
st.markdown("### High Confidence Matches")

high_conf_df = detail_df[detail_df["is_high_confidence"] == 1].copy()
high_conf_df = high_conf_df.sort_values("price_competitor", ascending=True)

if len(high_conf_df) > 0:
    display_high_conf = high_conf_df[
        [
            "competitor_vendor",
            "competitor_title",
            "price_competitor",
            "price_index",
            "price_gap_pct",
            "matching_score",
            "recommendation"
        ]
    ].copy()

    display_high_conf["price_competitor"] = display_high_conf["price_competitor"].round(2)
    display_high_conf["price_index"] = display_high_conf["price_index"].round(2)
    display_high_conf["matching_score"] = display_high_conf["matching_score"].round(2)

    st.dataframe(display_high_conf, width="stretch")
else:
    st.warning("No high confidence matches found for this product.")

# -------------------------
# Low confidence section
# -------------------------
st.markdown("### Low Confidence Matches")

low_conf_df = detail_df[detail_df["is_high_confidence"] == 0].copy()
low_conf_df = low_conf_df.sort_values("matching_score", ascending=False)

if len(low_conf_df) > 0:
    with st.expander("Show low confidence matches for manual review"):
        display_low_conf = low_conf_df[
            [
                "competitor_vendor",
                "competitor_title",
                "price_competitor",
                "price_index",
                "price_gap_pct",
                "matching_score",
                "recommendation"
            ]
        ].copy()

        display_low_conf["price_competitor"] = display_low_conf["price_competitor"].round(2)
        display_low_conf["price_index"] = display_low_conf["price_index"].round(2)
        display_low_conf["matching_score"] = display_low_conf["matching_score"].round(2)

        st.dataframe(display_low_conf, width="stretch")
else:
    st.info("No low confidence matches for this product.")

# -------------------------
# Charts
# -------------------------
st.markdown("### Competitor Price Comparison")

fig_price = px.bar(
    detail_df.sort_values("price_competitor", ascending=True),
    x="competitor_vendor",
    y="price_competitor",
    color="confidence_label",
    hover_data=["competitor_title", "matching_score", "recommendation", "price_gap_pct"],
    title="Competitor Prices by Vendor"
)
st.plotly_chart(fig_price, width="stretch")

st.markdown("### Matching Score Distribution")

fig_score = px.histogram(
    detail_df,
    x="matching_score",
    color="confidence_label",
    nbins=20,
    title="Distribution of Matching Scores"
)
st.plotly_chart(fig_score, width="stretch")

# -------------------------
# Recommendation explanation
# -------------------------
st.markdown("### Recommendation Logic")
st.write(
    """
    - **REPRICE_NOW**: average price index is above 1.10 with at least one high confidence competitor match  
    - **MONITOR**: average price index is slightly above market (1.03 to 1.10)  
    - **OK**: average price is close to market benchmark  
    - **BELOW_MARKET**: current price is below matched competitor benchmark  
    - **REVIEW_MATCH**: no sufficiently reliable competitor matches available
    """
)