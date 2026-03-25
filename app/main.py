from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from app.openai_client import extract_prescription_from_image
from app.schemas import PrescriptionResponse
from app.utils import validate_image_bytes

app = FastAPI(
    title="Prescription OCR API",
    version="1.1.0",
    description="OCR for handwritten medical prescriptions using GPT-4o vision",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}


@app.post("/prescriptions/ocr", response_model=PrescriptionResponse)
async def ocr_prescription(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=400, detail="Only JPEG and PNG images are supported")

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty file")

    try:
        validate_image_bytes(image_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        prescription_dict = await extract_prescription_from_image(
            image_bytes=image_bytes,
            content_type=file.content_type,
        )
        return JSONResponse(content=prescription_dict)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR failed: {e}")