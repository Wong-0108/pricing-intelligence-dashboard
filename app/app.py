import streamlit as st

st.set_page_config(
    page_title="Calibrax Pricing Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Calibrax Pricing Intelligence Dashboard")
st.write("AI-powered pricing intelligence prototype for merchandisers.")

st.markdown("### Current Status")
st.success("Project scaffold created successfully.")

st.markdown("### Next Steps")
st.write("- Inspect raw CSV")
st.write("- Clean and normalize data")
st.write("- Build SQLite database")
st.write("- Create overview and action center pages")