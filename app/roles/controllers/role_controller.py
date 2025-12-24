from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordBearer
from typing import List, Literal
from app.roles.dtos.role_dto import RoleDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_roles = [
    {
        "id": 1,
        "name": "Administrador",
        "description": "Administrador for forxite",
        "isActive": True,
        "createdAt": "2025-01-01T00:00:00Z",
        "createdBy": "system",
        "updatedAt": "2025-01-02T00:00:00Z",
        "updatedBy": "admin"
    },
    {
        "id": 2,
        "name": "Analista",
        "description": "Analista for forxite",
        "isActive": False,
        "createdAt": "2025-02-01T00:00:00Z",
        "createdBy": "system",
        "updatedAt": "2025-02-02T00:00:00Z",
        "updatedBy": "admin"
    },
    {
        "id": 3,
        "name": "Auditor",
        "description": "Auditor for forxite",
        "isActive": False,
        "createdAt": "2025-03-01T00:00:00Z",
        "createdBy": "system",
        "updatedAt": "2025-03-02T00:00:00Z",
        "updatedBy": "admin"
    }
]  

def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = verify_jwt(token)
        return payload
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
@router.get("/roles", response_model=List[RoleDTO], summary="Listar roles", description="Obtiene la lista completa de roles disponibles.")
def get_roles(token: str = Depends(verify_token)):
    return [RoleDTO(**r) if isinstance(r, dict) else r for r in fake_roles]

@router.get("/roles/{role_id}", response_model=RoleDTO)
def get_role_by_id(role_id: int, token: str = Depends(verify_token)):
    for role in fake_roles:
        if role["id"] == role_id:
            return role
    raise HTTPException(status_code=404, detail="Rol no encontrado")