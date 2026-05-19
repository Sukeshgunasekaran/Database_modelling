import os
import streamlit as st
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

st.title("Databricks Chat Interface")

# Sidebar for token input
with st.sidebar:
    st.header("Settings")
    token = st.text_input(
        "Databricks Token",
        value=os.environ.get("DATABRICKS_TOKEN", ""),
        type="password",
        help="Set DATABRICKS_TOKEN or DATABRICKS_PAT environment variable, or paste it here"
    )

# Input for user message
user_message = st.text_input("Enter your message:", "Explain leave policy")

# Button to send request
if st.button("Send"):
    url = "https://dbc-a6eccd76-432a.cloud.databricks.com/serving-endpoints/databricks-meta-llama-3.1-405b-instruct/invocations"

    # Use the token from sidebar or environment
    if not token:
        st.error("Databricks token not found. Please set DATABRICKS_TOKEN or DATABRICKS_PAT as an environment variable, or enter it in the sidebar.")
    else:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        data = {
            "messages": [
                {"role": "user", "content": user_message}
            ]
        }

        # Create a session with retries to handle transient failures and longer timeout
        session = requests.Session()
        retries = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["POST"])
        adapter = HTTPAdapter(max_retries=retries)
        session.mount("https://", adapter)

        try:
            response = session.post(url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            st.write(f"Status Code: {response.status_code}")
            st.write("Response:")
            st.json(response.json())
        except requests.exceptions.RequestException as e:
            st.error(f"Network error: {e}")
            # If the server returned a response, try to display it
            if getattr(e, 'response', None) is not None:
                try:
                    st.write("Response body:")
                    st.json(e.response.json())
                except Exception:
                    st.write(e.response.text)
