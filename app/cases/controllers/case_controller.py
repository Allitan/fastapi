from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from fastapi.security import OAuth2PasswordBearer
from typing import List, Literal
from app.cases.dtos.case_dto import CaseDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_cases = [
    {
        "id": 1,
        "name": "Caso Uno",
        "description": "Descripción del Caso Uno",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 1,
        "userId": 1,
        "priority": 2,
        "status": 1
    },
    {
        "id": 2,
        "name": "Caso Dos",
        "description": "Descripción del Caso Dos",
        "isActive": False,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 6,
        "findingId": 3,
        "userId": 2,
        "priority": 1,
        "status": 2
    },
    {
        "id": 3,
        "name": "Caso Tres",
        "description": "Descripción del Caso Tres",
        "isActive": True,
        "createdAt": "2024-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-03-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 2,
        "userId": 3,
        "priority": 3,
        "status": 2
    },
    {
        "id": 4,
        "name": "Caso Cuatro",
        "description": "Descripción del Caso Cuatro",
        "isActive": True,
        "createdAt": "2024-04-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-04-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 4,
        "userId": 1,
        "priority": 2,
        "status": 2
    },
    {
        "id": 5,
        "name": "Caso Cinco",
        "description": "Descripción del Caso Cinco",
        "isActive": False,
        "createdAt": "2023-05-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-05-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 5,
        "userId": 2,
        "priority": 1,
        "status": 1
    },
    {
        "id": 6,
        "name": "Caso Seis",
        "description": "Descripción del Caso Seis",
        "isActive": True,
        "createdAt": "2024-06-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-06-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 6,
        "userId": 3,
        "priority": 3,
        "status": 3
    },
    {
        "id": 7,
        "name": "Caso Siete",
        "description": "Descripción del Caso Siete",
        "isActive": True,
        "createdAt": "2024-07-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-07-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 7,
        "userId": 1,
        "priority": 2,
        "status": 2
    },
    {
        "id": 8,
        "name": "Caso Ocho",
        "description": "Descripción del Caso Ocho",
        "isActive": False,
        "createdAt": "2023-08-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-08-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 8,
        "userId": 2,
        "priority": 1,
        "status": 1
    },
    {
        "id": 9,
        "name": "Caso Nueve",
        "description": "Descripción del Caso Nueve",
        "isActive": True,
        "createdAt": "2024-09-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-09-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 9,
        "userId": 3,
        "priority": 2,
        "status": 2
    },
    {
        "id": 10,
        "name": "Caso Diez",
        "description": "Descripción del Caso Diez",
        "isActive": False,
        "createdAt": "2023-10-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-10-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 10,
        "userId": 1,
        "priority": 3,
        "status": 3
    },
    {
        "id": 11,
        "name": "Caso Once",
        "description": "Descripción del Caso Once",
        "isActive": True,
        "createdAt": "2024-11-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-11-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 11,
        "userId": 2,
        "priority": 1,
        "status": 1
    },
    {
        "id": 12,
        "name": "Caso Doce",
        "description": "Descripción del Caso Doce",
        "isActive": False,
        "createdAt": "2023-12-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-12-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 12,
        "userId": 3,
        "priority": 2,
        "status": 2
    },
    {
        "id": 13,
        "name": "Caso Trece",
        "description": "Descripción del Caso Trece",
        "isActive": True,
        "createdAt": "2024-01-15T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-16T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 13,
        "userId": 1,
        "priority": 3,
        "status": 3
    },
    {
        "id": 14,
        "name": "Caso Catorce",
        "description": "Descripción del Caso Catorce",
        "isActive": False,
        "createdAt": "2023-02-15T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-16T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 14,
        "userId": 2,
        "priority": 1,
        "status": 1
    },
    {
        "id": 15,
        "name": "Caso Quince",
        "description": "Descripción del Caso Quince",
        "isActive": True,
        "createdAt": "2024-03-15T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-03-16T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "findingId": 15,
        "userId": 3,
        "priority": 2,
        "status": 3
    }
]   


def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = verify_jwt(token)
        return payload
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
@router.get(
    "/cases/{companyId}",
    response_model=Page[CaseDTO],
    summary="Listar casos por compañía",
    description="Devuelve casos filtrados por companyId con paginación (page, limit)."
)
def get_cards_by_company(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [case for case in fake_cases if case["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))    


@router.get("/cases/{companyId}/{caseId}", response_model=CaseDTO)
def get_case_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    caseId: int = Path(..., description="ID del caso"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Caso no encontrado")
    for case in fake_cases:
        if case["companyId"] == companyId and case["id"] == caseId:
            return case
    raise HTTPException(status_code=404, detail="Caso no encontrado")