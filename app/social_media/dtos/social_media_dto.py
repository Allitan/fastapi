from pydantic import BaseModel
from typing import Optional

class SocialMediaDTO(BaseModel):
    id: int
    name: Optional[str] = None
    description: Optional[str] = None
    isActive: Optional[bool] = None
    createdAt: Optional[str] = None
    createdBy: Optional[str] = None
    updatedAt: Optional[str] = None
    updatedBy: Optional[str] = None
    client: str
    companyId: int
    url: str
    type: str