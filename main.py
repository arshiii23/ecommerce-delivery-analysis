import sqlite3
from pathlib import Path

import pandas as pd

base = Path(__file__).parent
conn = sqlite3.connect(base / "data" / "olist.db")

for name in ["orders", "order_items", "order_reviews", "customers", "products"]:
    df = pd.read_csv(base / "data" / f"olist_{name}_dataset.csv")
    df.to_sql(name, conn, if_exists="replace", index=False)
    print(f"\n{name}: {len(df)} rows")
    print(df.columns.tolist())

conn.close()