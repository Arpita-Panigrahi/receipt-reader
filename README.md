# AI-Powered Receipt Reader v0

Zero-shot receipt extraction from images using Gemini Vision, validated with Pydantic, cached in SQLite, served with Streamlit.

## Pipeline
Image validation and resize, Gemini Vision call with a structured schema, Pydantic validation, SQLite storage, SHA-256 duplicate cache, Streamlit UI with JSON and CSV export.

## Evaluation (CORD v2, first 20 validation receipts)
Model: gemini-3.5-flash-lite. Overall field-level accuracy: **0.981**.

| Field | n | Correct | Accuracy | Precision |
|---|---|---|---|---|
| item_name | 35 | 33 | 0.943 | 0.971 |
| item_total | 35 | 35 | 1.000 | 1.000 |
| quantity | 35 | 35 | 1.000 | 1.000 |
| subtotal | 11 | 10 | 0.909 | 1.000 |
| tax | 8 | 8 | 1.000 | 1.000 |
| total | 20 | 20 | 1.000 | 1.000 |
| unit_price | 12 | 12 | 1.000 | 1.000 |

<img width="1920" height="969" alt="demo png" src="https://github.com/user-attachments/assets/444fa69b-4e5c-4492-8aa1-b353684ff6ad" />

## Run locally
    pip install -r requirements.txt
    export GEMINI_API_KEY=your_key
    streamlit run app.py

Never commit API keys or receipt images.
