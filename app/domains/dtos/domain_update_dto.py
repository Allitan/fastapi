from pydantic import BaseModel
from typing import Optional

class UpdateDomainDTO(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    isActive: Optional[bool] = None