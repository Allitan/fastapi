from pydantic import BaseModel
from typing import Optional



class AppDTO(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    isActive: Optional[bool] = None
    createdAt: Optional[str] = None
    createdBy: Optional[str] = None
    updatedAt: Optional[str] = None
    updatedBy: Optional[str] = None
    companyId: int
    packageName: str
    url: Optional[str] = None