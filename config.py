import os

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_RETRIES = 3
BASE_DELAY_SECONDS = 2.0
MAX_SIDE = 1600
MAX_FILE_MB = 10
DB_PATH = os.getenv("RECEIPT_DB_PATH", "receipts.db")


def get_api_key() -> str:
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret("GEMINI_API_KEY")
    except ImportError:
        pass

    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key

    try:
        import streamlit as st
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass

    raise RuntimeError("GEMINI_API_KEY not found in Kaggle Secrets, env, or Streamlit secrets")
