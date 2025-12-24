from pydantic import BaseModel
from typing import Optional


class CreateDomainDTO(BaseModel):
    name: str
    description: Optional[str] = None
    isActive: Optional[bool] = True
