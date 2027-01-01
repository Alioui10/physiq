import base64
import io
from PIL import Image, ImageOps
from fastapi import HTTPException, UploadFile


ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_DIMENSION = 1536  # enough detail for the vision models


async def validate_and_encode_image(file: UploadFile, max_bytes: int) -> tuple[str, str]:
    """Read, validate, resize if needed, and return (base64_data, mime_type)."""
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported image type '{file.content_type}'. Use JPEG, PNG, or WebP.",
        )

    raw = await file.read()
    if len(raw) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Image exceeds maximum size of {max_bytes // (1024 * 1024)} MB.",
        )

    try:
        img = Image.open(io.BytesIO(raw))
        img.verify()
        img = Image.open(io.BytesIO(raw))  # re-open after verify
    except Exception:
        raise HTTPException(status_code=422, detail="Could not decode image file.")

    # Phones store portrait photos sideways plus a rotation tag: apply it, or the model sees a lying body
    img = ImageOps.exif_transpose(img)

    # Resize to max dimension while preserving aspect ratio
    img.thumbnail((MAX_DIMENSION, MAX_DIMENSION), Image.LANCZOS)

    # Re-encode as JPEG for consistent delivery to the API
    buf = io.BytesIO()
    rgb = img.convert("RGB")
    rgb.save(buf, format="JPEG", quality=90)
    buf.seek(0)

    return base64.b64encode(buf.read()).decode("utf-8"), "image/jpeg"
