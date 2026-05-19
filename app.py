import os
import requests
import streamlit as st

st.set_page_config(
    page_title="Local Chat UI",
    page_icon="🤖",
    layout="wide",
)

DEFAULT_URL = "https://dbc-a6eccd76-432a.cloud.databricks.com/serving-endpoints/databricks-meta-llama-3.1-405b-instruct/invocations"
DEFAULT_SYSTEM_PROMPT = "You are a helpful assistant. Answer the user clearly and concisely."

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_status" not in st.session_state:
    st.session_state.last_status = "Ready"

if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = DEFAULT_SYSTEM_PROMPT

with st.sidebar:
    st.header("Settings")
    st.markdown(
        "Use these options to configure the Databricks endpoint, bearer token, and system prompt for your local UI."
    )

    endpoint_url = st.text_input("Serving endpoint URL", value=st.session_state.get("endpoint_url", DEFAULT_URL))
    bearer_token = st.text_input(
        "Bearer token",
        value=st.session_state.get("bearer_token", os.environ.get("DATABRICKS_TOKEN", "")),
        type="password",
    )
    st.session_state.system_prompt = st.text_area(
        "System prompt",
        value=st.session_state.system_prompt,
        height=140,
    )
    timeout = st.number_input("Request timeout (seconds)", value=15, min_value=5, max_value=60)
    show_history = st.checkbox("Show raw conversation data", value=False)

    if st.button("Reset conversation"):
        st.session_state.messages = []
        st.session_state.last_status = "Conversation reset"
        st.experimental_rerun()

    st.markdown("---")
    st.write("### Localhost Command")
    st.code("python -m streamlit run app.py", language="shell")

    st.markdown("---")
    st.write("### Notes")
    st.write(
        "Use a valid Databricks bearer token and endpoint URL before sending requests. "
        "If the token is empty, the app will not attempt a request."
    )

st.session_state.endpoint_url = endpoint_url
st.session_state.bearer_token = bearer_token

def init_system_message():
    if not st.session_state.messages:
        st.session_state.messages.append({"role": "system", "content": st.session_state.system_prompt})

init_system_message()

st.title("🤖 Local Chat Frontend")
st.write(
    "This app runs locally and sends your chat messages to the configured Databricks model endpoint. "
    "Use the sidebar to update the endpoint, token, and system prompt."
)

status_container = st.empty()
status_container.info(f"Status: {st.session_state.last_status}")

container = st.container()

for msg in st.session_state.messages:
    if msg["role"] == "system":
        continue
    st.chat_message(msg["role"]).write(msg["content"])

if user_input := st.chat_input("Enter your question or request..."):
    st.chat_message("user").write(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    if not st.session_state.bearer_token:
        error_message = "Bearer token is required. Update it in the sidebar and try again."
        st.error(error_message)
        st.session_state.last_status = "Missing bearer token"
    else:
        payload = {"messages": st.session_state.messages}
        headers = {
            "Authorization": f"Bearer {st.session_state.bearer_token}",
            "Content-Type": "application/json",
        }

        try:
            response = requests.post(
                st.session_state.endpoint_url,
                headers=headers,
                json=payload,
                timeout=timeout,
            )
            st.session_state.last_status = f"HTTP {response.status_code}"
            if response.status_code == 200:
                result = response.json()
                try:
                    bot_reply = result["choices"][0]["message"]["content"]
                except (KeyError, IndexError, TypeError):
                    bot_reply = str(result)
            else:
                bot_reply = f"Error: {response.status_code} - {response.text}"

        except requests.exceptions.RequestException as exc:
            bot_reply = f"Request failed: {exc}"
            st.session_state.last_status = "Request error"

        st.chat_message("assistant").write(bot_reply)
        st.session_state.messages.append({"role": "assistant", "content": bot_reply})

if show_history:
    with st.expander("Conversation JSON"):
        st.json(st.session_state.messages)

with st.sidebar:
    st.markdown("---")
    st.write("### Runtime info")
    st.write(f"Messages: {len(st.session_state.messages)}")
    st.write(f"Timeout: {timeout}s")
    st.write(f"Endpoint: {st.session_state.endpoint_url}")
