from pydantic import BaseModel
from typing import Optional

class SocialNetworkDTO(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    isActive: Optional[bool] = None
    createdAt: Optional[str] = None
    createdBy: Optional[str] = None
    updatedAt: Optional[str] = None
    updatedBy: Optional[str] = None
    companyId: Optional[int] = None
    url: Optional[str] = None
    nicknameUser: str