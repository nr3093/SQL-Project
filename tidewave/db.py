import psycopg2
import pandas as pd

# ── DATABASE CONNECTION ────────────────────────────────────
# Fill in the details your professor gives you
DB_CONFIG = {
    "host":     "your-professors-server.edu",  # professor's server address
    "port":     5432,                           # default PostgreSQL port
    "database": "tidewave",                     # database name
    "user":     "your_username",                # your login
    "password": "your_password",                # your password
}

def get_connection():
    """Open a connection to the PostgreSQL server."""
    return psycopg2.connect(**DB_CONFIG)

def run_query(sql: str, params=None) -> pd.DataFrame:
    """Run a SELECT query and return results as a pandas DataFrame."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(sql, conn, params=params)
        return df
    finally:
        conn.close()
