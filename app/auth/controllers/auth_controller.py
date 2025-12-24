import os
import secrets
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError

from app.auth.repositories.user_repository import get_user_by_email, get_all_users
from ..dtos.auth_dto import LoginDTO, AuthResponseDTO
from ..utils.auth_util import verify_password, hash_password, create_access_token, verify_token


router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Usuario simulado
fake_user = {
    "email": "prueba@gmail.com",
    "password": hash_password("Password123"),
}

@router.post("/login", response_model=AuthResponseDTO)
def login(credentials: LoginDTO):
    if not credentials.email or not credentials.password:
        raise HTTPException(status_code=400, detail="Email y contraseña son requeridos")
    
    if credentials.email != fake_user["email"]:
        raise HTTPException(status_code=401, detail="Usuario incorrecto", headers={"WWW-Authenticate": "Bearer"})
    
    if not verify_password(credentials.password, fake_user["password"]):
        raise HTTPException(status_code=401, detail="Contraseña incorrecta", headers={"WWW-Authenticate": "Bearer"})
    
    access_token = create_access_token({"sub": credentials.email})
    # Generar refresh token temporal y único por login
    refresh_token = secrets.token_urlsafe(32)
    return AuthResponseDTO(
        accessToken=access_token,
        refreshToken=refresh_token,
        companyId=1,
        userId=2,
        roleId=1
    )

@router.get("/protected")
def protected_route(token: str = Depends(oauth2_scheme)):
    try:
        payload = verify_token(token)
        email: str = payload.get("sub")
        if not email:
            raise ValueError("Email no encontrado en el token")
    except (JWTError, ValueError):
        raise HTTPException(
            status_code=401, 
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"})
    
    return {"message": f"Hola, {email}. Has accedido a una ruta protegida."}

#@router.get("/users", response_model=list[UserListDTO])
#def list_users():
#    print("DATABASE_URL:", os.getenv("DATABASE_URL"))
#    users = get_all_users()
#    print("Usuarios encontrados:", users)
#    return [UserListDTO(id=user.id, email=user.email) for user in users]

