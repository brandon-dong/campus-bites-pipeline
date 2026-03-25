import psycopg2
from pathlib import Path

# Connection settings for the local Postgres container defined in docker-compose.yml
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "campus_bites",
    "user": "postgres",
    "password": "postgres",
}

# Path to the CSV file, resolved relative to this script's location
CSV_PATH = Path(__file__).parent / "data" / "campus_bites_orders.csv"

# DDL for the orders table — IF NOT EXISTS makes this safe to run multiple times
CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS orders (
    order_id            INTEGER PRIMARY KEY,
    order_date          DATE,
    order_time          TIME,
    customer_segment    TEXT,
    order_value         NUMERIC(10, 2),
    cuisine_type        TEXT,
    delivery_time_mins  INTEGER,
    promo_code_used     TEXT,
    is_reorder          TEXT
);
"""

def main():
    # Open a connection to the database
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        # `with conn` wraps the block in a transaction — commits on success, rolls back on error
        with conn:
            with conn.cursor() as cur:
                # Create the table if it doesn't already exist
                cur.execute(CREATE_TABLE)

                # Clear any existing rows so re-running the script doesn't duplicate data
                cur.execute("TRUNCATE TABLE orders;")

                # Stream the CSV into Postgres using COPY — faster than row-by-row inserts
                with open(CSV_PATH, "r") as f:
                    cur.copy_expert(
                        "COPY orders FROM STDIN WITH (FORMAT csv, HEADER true)",
                        f,
                    )

                # Confirm how many rows were loaded
                cur.execute("SELECT COUNT(*) FROM orders;")
                count = cur.fetchone()[0]
        print(f"Loaded {count} rows into orders.")
    finally:
        # Always close the connection, even if an error occurred
        conn.close()

if __name__ == "__main__":
    main()
