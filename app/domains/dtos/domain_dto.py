from pydantic import BaseModel
from typing import Optional

class DomainDTO(BaseModel):
    id: int
    name: str
    description: Optional[str]
    isActive: Optional[bool]
    createdAt: Optional[str]
    createdBy: Optional[str]
    updatedAt: Optional[str]
    updatedBy: Optional[str]
    companyId: int