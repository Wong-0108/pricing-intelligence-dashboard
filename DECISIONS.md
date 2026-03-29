# DECISIONS.md

## Overview

This project is a local-first pricing intelligence prototype designed for merchandisers to identify potential repricing opportunities from noisy competitor-matching data.

The goal was not to build a fully automated repricing engine, but to create a practical decision-support tool that helps users:
- identify overpriced products quickly
- inspect competitor evidence
- understand category-level pricing patterns
- query the system through both dashboards and natural language

---

## 1. Why Streamlit

I chose Streamlit because the assessment emphasized a working local prototype, reviewer usability, and practical decision-making rather than frontend complexity.

Streamlit allowed me to:
- build a multi-page business-facing interface quickly
- create an interactive dashboard with filters, tables, and charts
- keep the setup lightweight for local execution
- focus more time on data reasoning and product usefulness

This tradeoff favored reviewer experience and speed of iteration over custom frontend engineering.

---

## 2. Why SQLite

I used SQLite as the project database because it satisfies the requirement for a real persistent database while keeping local setup simple.

Reasons:
- no separate database server is needed
- easy for reviewers to run locally
- sufficient for the assessment dataset size
- supports structured modeling and queryability

For a production-scale system, I would likely move to PostgreSQL for better scalability and concurrency, but SQLite was the best choice for a portable local MVP.

---

## 3. Data Model Design

The dataset is match-level: each row represents one MR.DIY product matched to one competitor product.

To support both detailed inspection and high-level decision making, I used two logical layers:

### `competitor_matches`
Stores cleaned match-level rows such as:
- internal product
- competitor vendor
- competitor price
- matching score
- price index
- recommendation

This supports product detail inspection and evidence review.

### `product_summary`
Aggregates match-level data into product-level insights such as:
- average price index
- minimum competitor price
- number of high-confidence matches
- cheapest competitor vendor
- overpriced flag

This supports dashboard summaries and prioritization.

This separation makes the system more interpretable and easier to query.

---

## 4. Handling Messy Input Data

The CSV contained clear real-world issues:
- unused export artefacts such as `Column 1` and `Unnamed: 76`
- fully empty fields such as `s_currency_diy`
- many partially missing brand, scent, weight, and volume fields
- extreme price index values that suggested noisy matches or comparison issues

Instead of assuming the source was fully reliable, I explicitly profiled the dataset first and then built a cleaning step.

### Cleaning decisions
- dropped obvious artefact columns
- renamed key fields into business-readable names
- removed rows with invalid prices or invalid price index
- filtered out extreme `price_index` values outside a reasonable range
- preserved only meaningful fields for downstream analysis

This was important because raw AI or scraped matching outputs should not be trusted blindly.

---

## 5. Why Recommendation Logic Is Deterministic

I intentionally kept the core pricing recommendation logic deterministic and auditable instead of letting an LLM decide pricing actions.

The system uses rule-based thresholds such as:
- `REPRICE_NOW`
- `MONITOR`
- `OK`
- `BELOW_MARKET`
- `REVIEW_MATCH`

These rules are based on:
- average price index
- presence of high-confidence competitor matches

I chose this approach because:
- pricing recommendations should be explainable
- merchandisers need stable and reproducible outputs
- LLM-generated recommendations can be inconsistent or overly speculative
- assessment reviewers can inspect the logic directly

The LLM is used only to improve natural-language interaction and summarization, not to replace pricing logic.

---

## 6. Confidence-Aware Filtering

A major challenge in this dataset is that not every competitor match should influence a pricing decision.

Some matches may be weak due to:
- noisy text similarity
- incomplete brand or scent metadata
- possible unit inconsistencies
- imperfect competitor matching

To reduce risk, I introduced a high-confidence filter:
- `matching_score >= 0.65`
- competitor is not treated as MR.DIY vendor

Only sufficiently reliable rows contribute to product-level pricing recommendations by default.

Low-confidence rows are still visible in the Product Detail page for transparency and manual review.

This design reflects a real-world AI engineering principle:
**AI outputs should be reviewable and weighted by confidence, not consumed blindly.**

---

## 7. Unit and Comparison Considerations

The dataset includes several unit-related and per-unit pricing fields, but many of them are missing or sparsely populated.

Although a `consistent_unit_metric` field is available, the presence of extreme price ratios suggests that additional caution is still needed when comparing products.

Because of this:
- I did not rely exclusively on sparse unit fields
- I used the provided price index fields as the primary benchmark
- I added filtering to remove highly implausible extreme ratios
- I surfaced evidence for manual inspection instead of over-automating pricing decisions

In a production setting, I would further strengthen unit normalization and pack-size equivalence logic.

---

## 8. Why the Dashboard Is the Primary Interface

The assessment explicitly suggested that a conversational or query-style interface should complement the main workflow rather than replace it.

I designed the product so that:
- dashboards remain the primary operational interface
- merchandisers can browse category patterns and prioritized actions visually
- AI is added as an accelerator, not a replacement

This keeps the product grounded and practical for day-to-day use.

---

## 9. Why LangGraph

I added a lightweight LangGraph workflow to support natural-language analytics queries.

The graph handles:
1. routing the user question
2. selecting a controlled analysis path
3. calling deterministic analytics tools
4. generating a user-facing answer

I chose LangGraph instead of a fully open-ended agent because it offers:
- better control over workflow
- clearer architecture
- safer behavior
- easier explainability during review

This makes the assistant feel intelligent while still keeping it grounded in structured evidence.

---

## 10. Why the LLM Is Optional

The AI assistant supports two modes:

### Rule-based mode
Works without any API key.
- routing is done through predefined logic
- summary uses deterministic templates
- app remains fully functional

### LLM-enhanced mode
If an OpenAI API key is provided:
- the answer becomes more natural and business-friendly
- the response is still grounded in structured evidence from the tools

I chose this hybrid design because it improves usability without making the entire application dependent on an external API.

This keeps the prototype reviewer-friendly and locally runnable.

---

## 11. AI Usage During Development

AI tools were used during development to accelerate implementation, brainstorm architecture, and improve documentation clarity.

However:
- data cleaning logic
- filtering rules
- recommendation logic
- dashboard structure
- database modeling

were still intentionally designed as explicit, inspectable system behavior rather than hidden black-box outputs.

---

## 12. What I Would Improve Next

Given more time, I would extend the system in these directions:
- stronger unit normalization and pack-size equivalence logic
- weighted scoring for opportunity ranking
- export workflows for merchandisers
- better product search and entity resolution
- optional LLM-based intent classification with stricter validation
- migration from SQLite to PostgreSQL for larger-scale usage

---

## Final Reflection

My main goal was to build a prototype that is:
- practical
- explainable
- grounded in noisy real-world data
- helpful to merchandisers
- enhanced by AI without becoming a black box

The final system is intentionally designed as a decision-support tool rather than a fully autonomous pricing engine.