from pydantic import BaseModel, EmailStr, validator, Field

class LoginDTO(BaseModel):
    email: EmailStr
    password: str

    @validator('password')
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError('La contraseña debe tener al menos 8 caracteres')
        return value


class AuthResponseDTO(BaseModel):
    accessToken: str = Field(..., alias="accessToken")
    companyId: int = Field(..., alias="companyId")
    refreshToken: str = Field(..., alias="refreshToken")
    userId: int = Field(..., alias="userId")
    roleId: int = Field(..., alias="roleId")

    class Config:
        allow_population_by_field_name = True
