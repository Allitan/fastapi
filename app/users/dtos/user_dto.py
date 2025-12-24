from pydantic import BaseModel

class UserDTO(BaseModel):
    id: int
    name: str
    companyId: int
    email: str
    phone: str
    lastSignIn: str
    roleId: int
    createdAt: str
    createdBy: str
    status: int

