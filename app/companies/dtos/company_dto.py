from pydantic import BaseModel
from typing import Optional

class CompanyDTO(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    isActive: Optional[bool] = None
    createdAt: Optional[str] = None
    createdBy: Optional[str] = None
    updatedAt: Optional[str] = None
    updatedBy: Optional[str] = None
    image: Optional[str] = None
