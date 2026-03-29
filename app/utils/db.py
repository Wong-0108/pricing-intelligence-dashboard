import sqlite3
import pandas as pd

DB_PATH = "pricing_intelligence.db"


def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def load_product_summary():
    conn = get_connection()
    query = "SELECT * FROM product_summary"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def load_competitor_matches():
    conn = get_connection()
    query = "SELECT * FROM competitor_matches"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def load_product_detail(product_id):
    conn = get_connection()
    query = """
        SELECT *
        FROM competitor_matches
        WHERE product_id_diy = ?
        ORDER BY is_high_confidence DESC, price_competitor ASC
    """
    df = pd.read_sql_query(query, conn, params=(product_id,))
    conn.close()
    return df