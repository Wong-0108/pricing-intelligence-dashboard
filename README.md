# Calibrax Pricing Intelligence Dashboard

A local-first AI-enhanced pricing intelligence prototype for merchandisers.

This application helps users:

* identify potentially overpriced products
* compare internal products against competitor matches
* inspect high-confidence and low-confidence evidence
* analyze category-level pricing patterns
* query the system using natural language through a LangGraph-powered assistant

---

## Features

### 1. Overview Dashboard

Provides portfolio-level pricing visibility:

* number of products
* overpriced product count
* average price index
* category-level pricing patterns
* top potentially overpriced products

### 2. Action Center

A prioritized operational page for merchandisers:

* filter by category
* filter by recommendation type
* view top action items
* inspect pricing gap and cheapest competitor benchmark

### 3. Product Detail

Drill-down analysis for a selected product:

* product summary
* recommendation context
* competitor price comparison
* high-confidence vs low-confidence match inspection
* matching score distribution

### 4. Ask the Dashboard

A LangGraph-powered natural language analytics assistant:

* routes user questions into structured analysis workflows
* returns grounded answers using deterministic analytical tools
* displays supporting evidence tables
* supports optional OpenAI-powered summary enhancement

---

## Tech Stack

* Python
* Streamlit
* Pandas
* Plotly
* SQLite
* LangGraph
* LangChain
* OpenAI API (optional)

---

## Project Structure

```bash
calibrax-pricing-intelligence/
├── app/
│   ├── ai/
│   │   ├── graph.py
│   │   ├── prompts.py
│   │   ├── router.py
│   │   ├── state.py
│   │   └── tools.py
│   ├── pages/
│   │   ├── 1_Overview.py
│   │   ├── 2_Action_Center.py
│   │   ├── 3_Product_Detail.py
│   │   └── 4_Ask_the_Dashboard.py
│   ├── utils/
│   │   ├── db.py
│   │   ├── metrics.py
│   │   └── queries.py
│   └── app.py
├── data/
│   ├── raw/
│   │   └── pricing_data.csv
│   └── processed/
│       └── cleaned_pricing_data.csv
├── scripts/
│   ├── inspect_data.py
│   ├── clean_data.py
│   └── build_db.py
├── sql/
│   └── schema.sql
├── tests/
│   └── test_metrics.py
├── pricing_intelligence.db
├── .gitignore
├── DECISIONS.md
├── README.md
└── requirements.txt
```

---

## Setup Instructions

### 1. Create and activate a virtual environment

#### Windows PowerShell

```powershell
python -m venv venv
venv\Scripts\activate
```

---

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

---

### 3. Place the raw dataset

Put the provided CSV file here:

```bash
data/raw/pricing_data.csv
```

---

### 4. Inspect the raw data

```powershell
python scripts/inspect_data.py
```

This profiles the dataset structure, missing values, and key pricing fields.

---

### 5. Clean the data

```powershell
python scripts/clean_data.py
```

This will generate:

```bash
data/processed/cleaned_pricing_data.csv
```

---

### 6. Build the SQLite database

```powershell
python scripts/build_db.py
```

This will generate:

```bash
pricing_intelligence.db
```

---

### 7. Run the Streamlit app

```powershell
streamlit run app/app.py
```

---

## Optional: Enable LLM-Enhanced AI Summaries

The application works fully without any API key.

To enable OpenAI-powered answer enhancement in **Ask the Dashboard**, set your API key as an environment variable.

### Windows PowerShell

```powershell
$env:OPENAI_API_KEY="your_api_key_here"
```

Then run:

```powershell
streamlit run app/app.py
```

When enabled, the assistant will generate more natural business summaries while still using structured evidence from the dashboard tools.

---

## Supported Natural Language Queries

Examples:

* Which products need repricing attention?
* Show overpriced products in Storage
* Which competitor is usually cheapest?
* Summarize pricing issues for Bathroom
* Why is Spin Mop flagged?

---

## Recommendation Logic

The application uses deterministic pricing logic:

* **REPRICE_NOW**: average price index > 1.10 with reliable competitor evidence
* **MONITOR**: average price index slightly above benchmark
* **OK**: price is close to benchmark
* **BELOW_MARKET**: price is below benchmark
* **REVIEW_MATCH**: insufficiently reliable competitor evidence

This logic is intentionally rule-based for transparency and reproducibility.

---

## Confidence Handling

Not all competitor matches are equally trustworthy.

The system introduces a high-confidence filter based on:

* matching score threshold
* vendor-based exclusion logic

Only high-confidence rows are used by default for product-level recommendation logic.

Low-confidence rows remain visible for manual inspection.

---

## Design Principles

This prototype was built around the following principles:

* local-first usability
* explainable recommendations
* business-oriented prioritization
* confidence-aware use of noisy matching data
* AI as an enhancement layer, not a replacement for structured analytics

---

## Limitations

Current limitations include:

* simple confidence heuristic
* limited unit normalization
* local SQLite storage instead of production database infrastructure
* natural language assistant supports a focused set of analysis patterns
* optional LLM is used for summarization only, not autonomous decision making

---

## Future Improvements

Potential extensions:

* stronger unit normalization and pack-size comparison
* weighted opportunity scoring
* export workflows
* better product entity resolution
* PostgreSQL migration
* richer natural-language routing

---

## Notes

This project is intentionally designed as a decision-support tool rather than a fully autonomous pricing engine.

The dashboard remains the primary interface, while the conversational assistant complements it for faster exploration and explanation.
