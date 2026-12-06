import io
from PIL import Image
from config import MAX_SIDE, MAX_FILE_MB


def load_image(data: bytes) -> Image.Image:
    if len(data) > MAX_FILE_MB * 1024 * 1024:
        raise ValueError(f"File larger than {MAX_FILE_MB} MB")
    try:
        Image.open(io.BytesIO(data)).verify()
        img = Image.open(io.BytesIO(data))
    except Exception as e:
        raise ValueError("Not a valid image file") from e
    if img.format not in {"JPEG", "PNG"}:
        raise ValueError(f"Unsupported format: {img.format}")
    return img


def to_png_bytes(img: Image.Image) -> bytes:
    img = img.convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
