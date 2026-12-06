import hashlib
from database import get_by_hash, insert
from extraction_service import extract_receipt


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def get_or_extract(client, image_bytes: bytes):
    """Returns (record, cache_hit, error)."""
    h = sha256(image_bytes)
    hit = get_by_hash(h)
    if hit:
        return hit, True, None
    res = extract_receipt(client, image_bytes)
    if res.receipt is None:
        return None, False, res.error
    insert(h, res.receipt, res.warnings, res.ambiguous_fields)
    return get_by_hash(h), False, None
