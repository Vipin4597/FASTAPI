import streamlit as st
import requests

API_URL = "http://localhost:8000/predict"

st.title("Insurance Premium Prediction")

st.markdown("Enter your details to predict your insurance premium")

age=st.number_input("Age", min_value=0, max_value=120, value=30)
weight=st.number_input("Weight(kg)", min_value=0.0, value=65.0)
height=st.number_input("Height(m)", min_value=0.0, max_value=2.5, value=1.75)
income_lpa=st.number_input("Income(lakhs per annum)", min_value=0.1, value=10.0)
smoker=st.selectbox("Are you a smoker?", options=["Yes", "No"])
city=st.text_input("City", value="Guwahati")
occupation=st.selectbox("Occupation", options=["student", "unemployed", "private_job", "government_job", "business_owner", "freelancer", "retired"])

if st.button("predict premium"):
    input_data = {
        "age": age,
        "weight": weight,
        "height": height,
        "income_lpa": income_lpa,
        "smoker": smoker,
        "city": city,
        "occupation": occupation
    }
    try:
        response = requests.post(API_URL, json=input_data)
        if response.status_code == 200:
            result = response.json()
            st.success(f"Your insurance premium is {result['prediction']}")
        else:
            st.error(f"Error: {response.status_code} - {response.text}")
    except Exception as e:
        st.error(f"Error: {e}")