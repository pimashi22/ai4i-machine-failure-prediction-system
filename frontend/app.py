"""
Stage 10 - Frontend (Streamlit)

1. Start the backend first (project root):   uvicorn backend.main:app --reload
2. Then, in a second terminal:               streamlit run frontend/app.py
"""

import os

import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000/predict")

st.set_page_config(page_title="Machine Failure Risk Predictor", page_icon="🔧")
st.title("🔧 Machine Failure Risk Predictor")
st.write("Enter a machine's current sensor readings to check its failure risk.")

with st.form("prediction_form"):
    col1, col2 = st.columns(2)
    with col1:
        machine_type = st.selectbox(
            "Product Type", ["L", "M", "H"],
            help="L = Low quality, M = Medium quality, H = High quality",
        )
        air_temp = st.number_input("Air Temperature (K)", value=300.0, min_value=250.0, max_value=350.0)
        process_temp = st.number_input("Process Temperature (K)", value=310.0, min_value=250.0, max_value=350.0)
    with col2:
        rotational_speed = st.number_input("Rotational Speed (rpm)", value=1500.0, min_value=1.0, max_value=10000.0)
        torque = st.number_input("Torque (Nm)", value=40.0, min_value=0.0, max_value=500.0)
        tool_wear = st.number_input("Tool Wear (min)", value=100.0, min_value=0.0, max_value=1000.0)

    submitted = st.form_submit_button("Predict Failure Risk")

if submitted:
    payload = {
        "type": machine_type,
        "air_temp": air_temp,
        "process_temp": process_temp,
        "rotational_speed": rotational_speed,
        "torque": torque,
        "tool_wear": tool_wear,
    }
    try:
        response = requests.post(BACKEND_URL, json=payload, timeout=10)
        if response.status_code == 422:
            st.error("Some inputs are outside the allowed range. Please check the values.")
        else:
            response.raise_for_status()
            result = response.json()
            risk = result["risk_level"]
            prob = result["failure_probability"] * 100
            action = result["recommended_action"]

            if risk == "High":
                st.error(f"⚠️ Failure probability: {prob:.1f}%  |  **{risk} risk**")
            elif risk == "Medium":
                st.warning(f"⚠️ Failure probability: {prob:.1f}%  |  **{risk} risk**")
            else:
                st.success(f"✅ Failure probability: {prob:.1f}%  |  **{risk} risk**")
            st.info(f"**Recommended action:** {action}")
    except requests.exceptions.RequestException as e:
        st.error(f"Could not reach the backend. Is it running? ({e})")
