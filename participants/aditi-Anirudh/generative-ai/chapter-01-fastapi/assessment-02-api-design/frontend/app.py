
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/add"

st.set_page_config(
    page_title="Addition Calculator",
    page_icon="🧮",
    layout="centered"
)

st.title("🧮 Addition Calculator")

st.write("Enter two numbers to calculate their sum.")

num1 = st.number_input(
    "First Number",
    value=0.0
)

num2 = st.number_input(
    "Second Number",
    value=0.0
)

if st.button("Calculate Sum"):

    payload = {
        "num1": num1,
        "num2": num2
    }

    try:
        response = requests.post(
            API_URL,
            json=payload,
            timeout=10
        )

        response.raise_for_status()

        result = response.json()

        st.success(
            f"Result: {result['sum']}"
        )

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to FastAPI. Start the backend first.")

    except requests.exceptions.RequestException as error:
        st.error(f"API request failed: {error}")
