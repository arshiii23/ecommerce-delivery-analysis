import sqlite3
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, classification_report,
                             roc_auc_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

base = Path(__file__).parent
conn = sqlite3.connect(base / "data" / "olist.db")

# Only details known when the order is placed
query = """
WITH items AS (
    SELECT i.order_id,
           COUNT(*) AS item_count,
           SUM(i.price) AS total_price,
           SUM(i.freight_value) AS total_freight,
           SUM(p.product_weight_g) AS total_weight,
           MIN(s.seller_state) AS seller_state
    FROM order_items AS i
    LEFT JOIN products AS p ON i.product_id = p.product_id
    LEFT JOIN sellers AS s ON i.seller_id = s.seller_id
    GROUP BY i.order_id
)
SELECT o.order_purchase_timestamp AS purchased,
       c.customer_state AS state,
       items.seller_state,
       items.seller_state = c.customer_state AS same_state,
       CAST(strftime('%m', o.order_purchase_timestamp) AS INTEGER) AS month,
       CAST(strftime('%w', o.order_purchase_timestamp) AS INTEGER) AS weekday,
       julianday(date(o.order_estimated_delivery_date))
       - julianday(date(o.order_purchase_timestamp)) AS promised_days,
       items.item_count, items.total_price,
       items.total_freight, items.total_weight,
       date(o.order_delivered_customer_date)
       > date(o.order_estimated_delivery_date) AS is_late
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
JOIN items ON o.order_id = items.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
ORDER BY purchased;
"""
df = pd.read_sql(query, conn)
conn.close()

numbers = ["month", "weekday", "promised_days", "item_count",
           "total_price", "total_freight", "total_weight", "same_state"]
categories = ["state", "seller_state"]
features = numbers + categories

# Oldest 60% to train, next 20% to choose a model, newest 20% to test
a, b = int(len(df) * 0.6), int(len(df) * 0.8)
train, valid, test = df.iloc[:a], df.iloc[a:b], df.iloc[b:]


def build(model):
    prep = ColumnTransformer([
        ("num", Pipeline([("fill", SimpleImputer(strategy="median")),
                          ("scale", StandardScaler())]), numbers),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categories),
    ])
    return Pipeline([("prep", prep), ("model", model)])


models = {
    "Logistic regression": LogisticRegression(
        class_weight="balanced", max_iter=1000),
    "Random forest": RandomForestClassifier(
        n_estimators=200, min_samples_leaf=50,
        class_weight="balanced", random_state=42),
}

scores = {}
for name, model in models.items():
    pipe = build(model).fit(train[features], train["is_late"])
    prob = pipe.predict_proba(valid[features])[:, 1]
    scores[name] = average_precision_score(valid["is_late"], prob)
    print(f"{name}: validation average precision {scores[name]:.3f}")

best = max(scores, key=scores.get)
older = df.iloc[:b]
final = build(models[best]).fit(older[features], older["is_late"])

prob = final.predict_proba(test[features])[:, 1]
pred = final.predict(test[features])

print("\nBest model:", best)
print("Test late rate:", round(test["is_late"].mean(), 3))
print("Average precision:",
      round(average_precision_score(test["is_late"], prob), 3))
print("ROC AUC:", round(roc_auc_score(test["is_late"], prob), 3))
print(classification_report(test["is_late"], pred))

joblib.dump(final, base / "late_model.joblib")