import base64
import json
import httpx

from app.config import settings

OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"


def _bytes_to_data_url(image_bytes: bytes, content_type: str) -> str:
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{content_type};base64,{b64}"


async def extract_prescription_from_image(image_bytes: bytes, content_type: str) -> dict:
    image_url = _bytes_to_data_url(image_bytes, content_type)

    headers = {
    #     "Authorization": f"{Bearer, OPENAI_API_KEY}",
    #     "Content-Type": "application/json",
    }

    system_prompt = (
        "You are an OCR engine specialized in handwritten medical prescriptions. "
        "Extract ONLY what is clearly legible. If unsure, set the field to null and "
        "explain uncertainties in the 'notes' field. "
        "Do not add any commentary outside the JSON."
    )

    # NOTE: new schema includes raw_lines[]
    user_instructions = (
        "Read the prescription image and return STRICT JSON with this schema:\n"
        "{\n"
        '  "patient_name": string | null,\n'
        '  "doctor_name": string | null,\n'
        '  "date": string | null,\n'
        '  "medicines": [\n'
        "    {\n"
        '      "name": string | null,\n'
        '      "dose": string | null,\n'
        '      "frequency": string | null,\n'
        '      "duration": string | null\n'
        "    }\n"
        "  ],\n"
        '  "notes": string,\n'
        '  "raw_text": string,\n'
        '  "raw_lines": string[] | null\n'
        "}\n"
        "Definitions:\n"
        "- 'raw_text' must contain the full extracted text with newline characters between lines.\n"
        "- 'raw_lines' must be a list of individual lines in reading order (or null if you cannot segment lines).\n"
        "Rules:\n"
        "1) Output must be valid JSON (no comments, trailing commas, or extra text).\n"
        "2) Use null when information is unreadable; do not guess.\n"
        "3) Do not add any extra top-level fields beyond those in the schema.\n"
    )

    payload = {
        "model": "gpt-4o",
        "messages": [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_instructions},
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            },
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0,
        "max_tokens": 800,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(OPENAI_API_URL, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    content = data["choices"][0]["message"]["content"]
    prescription_dict = json.loads(content)
    return prescription_dict