<<<<<<< HEAD
# Databricks Chat Interface

A simple Streamlit app that sends messages to a Databricks serving endpoint.

## Project structure

```
project-folder/
│── app.py
│── requirements.txt
│── .gitignore
│── README.md
```

## Setup

1. Create a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Set your Databricks token:

```powershell
$env:DATABRICKS_TOKEN="your_databricks_pat"
```

4. Run the Streamlit app:

```powershell
streamlit run app.py
```

## Notes

- Set `DATABRICKS_TOKEN` in your environment to avoid hardcoding credentials.
- If your Databricks endpoint needs a private network or VPN, ensure your machine has access.
- Use the sidebar in `app.py` to configure endpoint URL, bearer token, system prompt, and timeout.
=======
# Databricks_datamodelling
>>>>>>> ee89bf3b0ab9526707ba98eb5efa8fea72533b2e
