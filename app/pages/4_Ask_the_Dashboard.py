import os
import pandas as pd
import streamlit as st

from ai.graph import pricing_analyst_graph

st.title("Ask the Dashboard")
st.caption("LangGraph-powered natural language analytics assistant")

if os.getenv("OPENAI_API_KEY"):
    st.success("LLM-enhanced mode is enabled.")
else:
    st.info("Running in rule-based mode. Add OPENAI_API_KEY to enable richer AI summaries.")

example_questions = [
    "Which products need repricing attention?",
    "Show overpriced products in Storage",
    "Which competitor is usually cheapest?",
    "Summarize pricing issues for Bathroom",
    "Why is Spin Mop flagged?",
]

selected_example = st.selectbox("Example questions", [""] + example_questions)

question = st.text_input(
    "Ask a question about the pricing data",
    value=selected_example,
    placeholder="e.g. Which products need repricing attention?"
)

run_clicked = st.button("Run analysis")

if run_clicked:
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Analyzing pricing data..."):
            result = pricing_analyst_graph.invoke({"question": question})

        st.markdown("### Answer")
        st.write(result.get("answer", "No answer generated."))

        data = result.get("result_table")

        st.markdown("### Supporting Evidence")

        if isinstance(data, pd.DataFrame):
            if data.empty:
                st.info("No supporting rows found.")
            else:
                st.dataframe(data, width="stretch")

        elif isinstance(data, dict):
            summary = data.get("summary")
            table = data.get("table")

            if summary:
                st.markdown("#### Structured Summary")
                st.json(summary)

            if isinstance(table, pd.DataFrame):
                if table.empty:
                    st.info("No supporting rows found.")
                else:
                    st.dataframe(table, width="stretch")
        else:
            st.info("No supporting evidence available.")

st.markdown("### Supported question types")
st.write(
    """
    - Which products need repricing attention?
    - Show overpriced products in a category
    - Which competitor is usually cheapest?
    - Summarize pricing issues for a category
    - Why is a product flagged?
    """
)