from pydantic import BaseModel
from typing import Optional

class CompromisedCardDTO(BaseModel):
    id: int
    name: str
    description: Optional[str]
    isActive: Optional[bool]
    createdAt: Optional[str]
    createdBy: Optional[str]
    updatedAt: Optional[str]
    updatedBy: Optional[str]
    companyId: int
    code: str
    bin: str
    date: str
    previousDetections: int
    numberMasked: str
    expiration: str
    cvvMasked: str
