from typing import List, Optional
from pydantic import BaseModel

class Medicine(BaseModel):
    name: Optional[str] = None
    dose: Optional[str] = None
    frequency: Optional[str] = None
    duration: Optional[str] = None

class PrescriptionResponse(BaseModel):
    patient_name: Optional[str] = None
    doctor_name: Optional[str] = None
    date: Optional[str] = None
    medicines: List[Medicine] = []
    notes: str
    raw_text: str
    raw_lines: Optional[List[str]] = None