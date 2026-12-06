from dataclasses import dataclass, field
from typing import List, Optional

from google.genai import errors
from pydantic import ValidationError

from config import MODEL_NAME
from gemini_service import extract_raw_receipt
from receipt_schema import Receipt


@dataclass
class ExtractionResult:
    receipt: Optional[Receipt]
    warnings: List[str] = field(default_factory=list)
    ambiguous_fields: List[str] = field(default_factory=list)
    error: Optional[str] = None


def extract_receipt(client, image_bytes: bytes, mime_type: str = "image/png",
                    model: str = MODEL_NAME) -> ExtractionResult:
    try:
        raw = extract_raw_receipt(client, image_bytes, mime_type, model=model)
    except errors.APIError as e:
        return ExtractionResult(None, error=f"API error {e.code}")
    except Exception as e:
        return ExtractionResult(None, error=f"Extraction failed: {e}")

    try:
        data = raw.model_dump(exclude={"ambiguous_fields"})
        receipt = Receipt.model_validate(data)
    except ValidationError as e:
        msgs = "; ".join(
            f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}"
            for err in e.errors()
        )
        return ExtractionResult(
            None,
            ambiguous_fields=raw.ambiguous_fields,
            error=f"Validation failed: {msgs}",
        )

    warnings = receipt.consistency_warnings()
    status = "success"
    if receipt.total is None or not receipt.items or warnings:
        status = "partial"
    receipt = receipt.model_copy(update={"extraction_status": status})

    return ExtractionResult(receipt, warnings, raw.ambiguous_fields)
