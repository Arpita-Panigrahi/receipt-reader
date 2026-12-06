import random
import time

from google import genai
from google.genai import errors, types

from config import BASE_DELAY_SECONDS, MAX_RETRIES, MODEL_NAME, get_api_key
from receipt_schema import RawReceipt

RETRYABLE_CODES = {429, 500, 502, 503, 504}

from receipt_prompt import EXTRACTION_PROMPT as DEFAULT_PROMPT


def get_client() -> genai.Client:
    return genai.Client(api_key=get_api_key())


def extract_raw_receipt(
    client: genai.Client,
    image_bytes: bytes,
    mime_type: str = "image/png",
    prompt: str = DEFAULT_PROMPT,
    model: str = MODEL_NAME,
) -> RawReceipt:
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.models.generate_content(
                model=model,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                    prompt,
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=RawReceipt,
                    temperature=0,
                ),
            )
            if response.parsed is None:
                raise ValueError("Model returned no parseable JSON")
            return response.parsed

        except errors.APIError as e:
            if e.code not in RETRYABLE_CODES or attempt == MAX_RETRIES:
                raise
            delay = BASE_DELAY_SECONDS * (2 ** (attempt - 1)) + random.uniform(0, 1)
            print(f"API error {e.code}. Retry {attempt}/{MAX_RETRIES - 1} in {delay:.1f}s")
            time.sleep(delay)
