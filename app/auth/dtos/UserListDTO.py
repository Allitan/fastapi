from pydantic import BaseModel

class UserListDTO(BaseModel):
    id: int
    email: str