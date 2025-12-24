from pydantic import BaseModel
from typing import Optional

class CaseDTO(BaseModel):
    id: int
    name: str
    description: Optional[str]
    isActive: Optional[bool]
    createdAt: Optional[str]
    createdBy: Optional[str]
    updatedAt: Optional[str]
    updatedBy: Optional[str]
    companyId: int
    findingId: int
    userId: int
    priority: int
    status: int


