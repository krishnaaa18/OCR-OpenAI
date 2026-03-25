from io import BytesIO
from PIL import Image

def validate_image_bytes(image_bytes: bytes) -> None:
    try:
        img = Image.open(BytesIO(image_bytes))
        img.verify()
    except Exception:
        raise ValueError("Invalid or corrupted image file")