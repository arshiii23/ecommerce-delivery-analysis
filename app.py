from datetime import date
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st


@st.cache_resource
def load_model():
    return joblib.load(Path(__file__).parent / "late_model.joblib")


model = load_model()
states, seller_states = (
    model.named_steps["prep"].named_transformers_["cat"].categories_
)

st.title("Late Delivery Risk Demo")
st.warning("A learning demo. The model is weak (test ROC AUC 0.60), "
           "so don't rely on it for decisions.")

state = st.selectbox("Customer state", list(states))
seller = st.selectbox("Seller state", list(seller_states))
bought = st.date_input("Purchase date", date(2018, 6, 1))
days = st.number_input("Promised delivery (days)", 1, 200, 20)
items = st.number_input("Number of items", 1, 20, 1)
price = st.number_input("Total price (R$)", 1.0, 20000.0, 100.0)
freight = st.number_input("Freight (R$)", 0.0, 2000.0, 20.0)
weight = st.number_input("Total weight (g)", 1, 200000, 1000)

if st.button("Estimate risk"):
    order = pd.DataFrame([{
        "month": bought.month,
        "weekday": bought.isoweekday() % 7,
        "promised_days": days,
        "item_count": items,
        "total_price": price,
        "total_freight": freight,
        "total_weight": weight,
        "same_state": int(state == seller),
        "state": state,
        "seller_state": seller,
    }])
    score = model.predict_proba(order)[0, 1]
    st.metric("Model risk score (0 to 1)", f"{score:.2f}")
    st.caption("Use it to compare orders. It is not the chance of being late.")