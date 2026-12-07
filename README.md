# AI-Powered Receipt Reader v0

Extract structured data from receipt images with Gemini Vision. Output is validated with Pydantic, cached in SQLite and served through a Streamlit app.

**Live app:** private, invite-only.

<img width="1920" height="969" alt="App screenshot" src="https://github.com/user-attachments/assets/444fa69b-4e5c-4492-8aa1-b353684ff6ad" />

## Features

- Zero-shot extraction with a prompt and a schema, no model training
- Strict validation of dates and amounts using `Decimal`
- Missing fields stay `null`, never invented
- Ambiguous fields flagged by the model and shown in the UI
- SHA-256 image hashing prevents repeated API calls for identical images
- Retry with backoff on rate-limit and server errors
- Receipt history with JSON and CSV export

## Architecture

```
Receipt image
   -> Image validation and resize (Pillow)
   -> Gemini Vision with structured output
   -> Pydantic validation and consistency checks
   -> SQLite storage with SHA-256 cache
   -> Streamlit UI -> JSON / CSV export
```

## Example output

```json
{
  "merchant_name": "404",
  "items": [
    {"item_name": "Kopi Susu Kolonel", "quantity": "1", "unit_price": null, "total_price": "23000"}
  ],
  "subtotal": null,
  "total": "23000",
  "payment_method": "Tunai",
  "extraction_status": "success"
}
```

Source prices were printed as `23.000` (Indonesian thousands separator) and normalized to `23000`.

## Evaluation

Dataset: first 20 validation receipts of [CORD v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2).
Model: `gemini-3.5-flash-lite`.
Overall field-level accuracy: **0.981**.

| Field | n | Correct | Accuracy | Precision |
|---|---|---|---|---|
| item_name | 35 | 33 | 0.943 | 0.971 |
| item_total | 35 | 35 | 1.000 | 1.000 |
| quantity | 35 | 35 | 1.000 | 1.000 |
| unit_price | 12 | 12 | 1.000 | 1.000 |
| subtotal | 11 | 10 | 0.909 | 1.000 |
| tax | 8 | 8 | 1.000 | 1.000 |
| total | 20 | 20 | 1.000 | 1.000 |

Remaining errors: one item name with extra printed modifier text, one missed subtotal, one item name returned as null.

**Evaluation notes**
- Number parsing and schema rules were refined on these same 20 receipts, so this is a development-set result.
- Merchant and date are not scored because CORD v2 annotations do not include them.
- Items are matched by position, and scoring uses exact string match.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit interface |
| `config.py` | Model name, limits, API key loading |
| `receipt_schema.py` | Pydantic models |
| `receipt_prompt.py` | Extraction prompt |
| `gemini_service.py` | Gemini API call with retry |
| `extraction_service.py` | Extraction plus validation |
| `database.py` | SQLite CRUD |
| `cache_service.py` | SHA-256 duplicate detection |
| `image_utils.py` | Image validation and resizing |
| `number_utils.py` | Number format normalization |
| `evaluation.py` | Accuracy and precision metrics |

## Tech stack

Python, Google Gen AI SDK, Gemini Flash, Pydantic, SQLite, Pillow, Streamlit, Hugging Face `datasets`. Free tiers only.
