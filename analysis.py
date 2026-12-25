import sqlite3
from pathlib import Path

import pandas as pd

db = Path(__file__).parent / "data" / "olist.db"
conn = sqlite3.connect(db)

query = """
WITH reviews AS (
    SELECT order_id, AVG(review_score) AS score
    FROM order_reviews
    GROUP BY order_id
),
delivered AS (
    SELECT order_id,
           julianday(date(order_delivered_customer_date))
           - julianday(date(order_estimated_delivery_date)) AS days_late
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
)
SELECT
    CASE
        WHEN d.days_late <= 0 THEN '1. On time'
        WHEN d.days_late <= 3 THEN '2. 1-3 days late'
        WHEN d.days_late <= 7 THEN '3. 4-7 days late'
        ELSE '4. 8+ days late'
    END AS delay_group,
    COUNT(*) AS orders,
    ROUND(AVG(r.score), 2) AS avg_score,
    ROUND(100.0 * AVG(r.score <= 2), 2) AS low_score_percent
FROM delivered AS d
JOIN reviews AS r ON d.order_id = r.order_id
GROUP BY delay_group
ORDER BY delay_group;
"""

print(pd.read_sql(query, conn).to_string(index=False))
conn.close()