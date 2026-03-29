-- Raw cleaned matches (1 row = 1 competitor match)
CREATE TABLE competitor_matches (
    match_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id_diy TEXT,
    diy_title TEXT,
    category TEXT,
    product_type TEXT,
    price_diy REAL,
    price_competitor REAL,
    competitor_title TEXT,
    competitor_vendor TEXT,
    matching_score REAL,
    price_index REAL,
    normalised_price_index REAL,
    is_high_confidence INTEGER,
    recommendation TEXT,
    price_gap_pct REAL
);

-- Aggregated product-level summary
CREATE TABLE product_summary (
    product_id_diy TEXT PRIMARY KEY,
    diy_title TEXT,
    category TEXT,
    product_type TEXT,
    our_price REAL,
    match_count INTEGER,
    high_conf_match_count INTEGER,
    avg_price_index REAL,
    min_price_index REAL,
    max_price_index REAL,
    best_competitor_price REAL,
    cheapest_competitor_vendor TEXT,
    overpriced_flag INTEGER
);