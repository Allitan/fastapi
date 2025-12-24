from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordBearer
from typing import List, Literal
from app.companies.dtos.company_dto import CompanyDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Datos simulados
fake_companies = [
    {
        "id": 1,
        "name": "Empresa Uno",
        "description": "Descripción de la Empresa Uno",
        "isActive": True,
        "createdAt": "2025-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-01-02T00:00:00Z",
        "updatedBy": "admin",
        "image": "http://example.com/image1.png"
    },
    {
        "id": 2,
        "name": "Empresa Dos",
        "description": "Descripción de la Empresa Dos",
        "isActive": False,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-02T00:00:00Z",
        "updatedBy": "admin",
        "image": "http://example.com/image2.png"
    },
    {
        "id": 3,
        "name": "Empresa Tres",
        "description": "Descripción de la Empresa Tres",
        "isActive": True,
        "createdAt": "2024-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-03-02T00:00:00Z",
        "updatedBy": "admin",
        "image": "http://example.com/image3.png"
    },
    {
        "id": 4,
        "name": "Empresa Cuatro",
        "description": "Descripción de la Empresa Cuatro",
        "isActive": True,
        "createdAt": "2024-04-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-04-02T00:00:00Z",
        "updatedBy": "admin",
        "image": "http://example.com/image4.png"
    },
    {
        "id": 5,
        "name": "Empresa Cinco",
        "description": "Descripción de la Empresa Cinco",
        "isActive": False,
        "createdAt": "2022-05-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2022-05-02T00:00:00Z",
        "updatedBy": "admin",
        "image": "http://example.com/image5.png"
    },
    {
        "id": 6,
        "name": "Empresa Seis",
        "description": "Descripción de la Empresa Seis",
        "isActive": True,
        "createdAt": "2024-06-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-06-02T00:00:00Z",
        "updatedBy": "admin",
        "image": "http://example.com/image6.png"
    },
    {
        "id": 7,
        "name": "Empresa Siete",
        "description": "Descripción de la Empresa Siete",
        "isActive": True,
        "createdAt": "2023-07-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-07-02T00:00:00Z",
        "updatedBy": "admin",
        "image": "http://example.com/image7.png"
    },
    {
        "id": 8,
        "name": "Empresa Ocho",
        "description": "Descripción de la Empresa Ocho",
        "isActive": False,
        "createdAt": "2022-08-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2022-08-02T00:00:00Z",
        "updatedBy": "admin",
        "image": "http://example.com/image8.png"
    },
    {
        "id": 9,
        "name": "Empresa Nueve",
        "description": "Descripción de la Empresa Nueve",
        "isActive": True,
        "createdAt": "2024-09-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-09-02T00:00:00Z",
        "updatedBy": "admin",
        "image": "http://example.com/image9.png"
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
    
@router.get(
    "/companies",
    response_model=Page[CompanyDTO],
    summary="Listar compañías",
    description="Devuelve compañías con paginación (page, limit)."
)
def get_companies(
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    return paginate(fake_companies, Params(page=params.page, size=limit))

@router.get("/companies/{companyId}", response_model=CompanyDTO)
def get_company_by_id(companyId: int, token: str = Depends(verify_token)):
    for company in fake_companies:
        if company["id"] == companyId:
            return company
    raise HTTPException(status_code=404, detail="Empresa no encontrada")
