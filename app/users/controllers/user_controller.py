from fastapi import APIRouter, HTTPException, Depends, HTTPException, status, Path, Query
from fastapi.security import OAuth2PasswordBearer
from typing import List, Literal
from app.users.dtos.user_dto import UserDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params

router = APIRouter()
oauth_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_users= [
    {

        "id": 1,
        "name": "Juan Perez",
        "companyId": 1,
        "email": "juan.perez@example.com",
        "phone": "+1234567890",
        "lastSignIn": "2025-01-01T00:00:00Z",
        "roleId": 1,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 2,
        "name": "Maria Gomez",
        "companyId": 1,
        "email": "maria.gomez@example.com",
        "phone": "+0987654321",
        "lastSignIn": "2025-05-15T08:30:00Z",
        "roleId": 3,
        "createdAt": "2023-05-10T00:00:00Z",
        "createdBy": "admin",
        "status": 2
    },
    {
        "id": 3,
        "name": "Carlos Ruiz",
        "companyId": 1,
        "email": "carlos.ruiz@example.com",
        "phone": "+1122334455",
        "lastSignIn": "2024-12-20T14:45:00Z",
        "roleId": 2,
        "createdAt": "2024-03-15T00:00:00Z",
        "createdBy": "admin",
        "status": 2
    },
    {
        "id": 4,
        "name": "Ana Martinez",
        "companyId": 1,
        "email": "anamarquez@example.com",
        "phone": "+5566778899",
        "lastSignIn": "2025-02-10T10:15:00Z",
        "roleId": 3,
        "createdAt": "2024-06-20T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 5,
        "name": "Luis Fernandez",
        "companyId": 1,
        "email": "luisfernandez@example.com",
        "phone": "+6677889900",
        "lastSignIn": "2023-11-05T09:00:00Z",
        "roleId": 3,
        "createdAt": "2023-09-25T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 6,
        "name": "Sofia Lopez",
        "companyId": 1,
        "email": "sofia.lopez@example.com",
        "phone": "+7788990011",
        "lastSignIn": "2024-10-30T16:20:00Z",
        "roleId": 2,
        "createdAt": "2024-08-05T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 7,
        "name": "Miguel Torres",
        "companyId": 1,
        "email": "miguel.torres@example.com",
        "phone": "+8899001122",
        "lastSignIn": "2025-03-12T11:10:00Z",
        "roleId": 2,
        "createdAt": "2024-11-15T00:00:00Z",
        "createdBy": "admin",
        "status": 2
    },
    {
        "id": 8,
        "name": "Laura Sanchez",
        "companyId": 1,
        "email": "laura.sanchez@example.com",
        "phone": "+9900112233",
        "lastSignIn": "2023-12-22T13:55:00Z",
        "roleId": 1,
        "createdAt": "2023-10-30T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 9,
        "name": "Diego Ramirez",
        "companyId": 1,
        "email": "diego.ramirez@example.com",
        "phone": "+1011121314",
        "lastSignIn": "2024-09-18T15:40:00Z",
        "roleId": 2,
        "createdAt": "2024-07-22T00:00:00Z",
        "createdBy": "admin",
        "status": 2
    },
    {
        "id": 10,
        "name": "Elena Castillo",
        "companyId": 1,
        "email": "elena.castillo@example.com",
        "phone": "+1213141516",
        "lastSignIn": "2025-04-25T12:25:00Z",
        "roleId": 2,
        "createdAt": "2024-12-01T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 11,
        "name": "Fernando Morales",
        "companyId": 1,
        "email": "fernando.morales@example.com",
        "phone": "+1314151617",
        "lastSignIn": "2023-10-15T14:30:00Z",
        "roleId": 3,
        "createdAt": "2023-08-18T00:00:00Z",
        "createdBy": "admin",
        "status": 2
    },
    {
        "id": 12,
        "name": "Gabriela Rojas",
        "companyId": 1,
        "email": "gabriela.rojas@example.com",
        "phone": "+1415161718",
        "lastSignIn": "2024-08-08T10:05:00Z",
        "roleId": 2,
        "createdAt": "2024-05-12T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 13,
        "name": "Javier Vega",
        "companyId": 1,
        "email": "javier.vega@example.com",
        "phone": "+1516171819",
        "lastSignIn": "2025-02-28T09:45:00Z",
        "roleId": 3,
        "createdAt": "2024-03-30T00:00:00Z",
        "createdBy": "admin",
        "status": 2
    },
    {
        "id": 14,
        "name": "Natalia Fuentes",
        "companyId": 1,
        "email": "natalia.fuentes@example.com",
        "phone": "+1617181920",
        "lastSignIn": "2023-11-11T11:11:00Z",
        "roleId": 3,
        "createdAt": "2023-09-01T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 15,
        "name": "Ricardo Silva",
        "companyId": 1,
        "email": "ricardo.silva@example.com",
        "phone": "+1718192021",
        "lastSignIn": "2024-07-07T07:07:00Z",
        "roleId": 2,
        "createdAt": "2024-04-14T00:00:00Z",
        "createdBy": "admin",
        "status": 2
    },
    {
        "id": 16,
        "name": "Valeria Navarro",
        "companyId": 1,
        "email": "valeria.navarro@example.com",
        "phone": "+1819202122",
        "lastSignIn": "2025-01-20T20:20:00Z",
        "roleId": 2,
        "createdAt": "2024-02-25T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 17,
        "name": "Sergio Campos",
        "companyId": 1,
        "email": "sergio.campos@example.com",
        "phone": "+1920212223",
        "lastSignIn": "2023-12-12T12:12:00Z",
        "roleId": 3,
        "createdAt": "2023-10-05T00:00:00Z",
        "createdBy": "admin",
        "status": 2
    },
    {
        "id": 18,
        "name": "Cecilia Duarte",
        "companyId": 1,
        "email": "cecilia.duarte@example.com",
        "phone": "+2021222324",
        "lastSignIn": "2024-09-09T09:09:00Z",
        "roleId": 2,
        "createdAt": "2024-06-18T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 19,
        "name": "Andres Molina",
        "companyId": 1,
        "email": "andres.molina@example.com",
        "phone": "+2122232425",
        "lastSignIn": "2025-03-03T03:03:00Z",
        "roleId": 3,
        "createdAt": "2024-01-30T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 20,
        "name": "Isabela Ponce",
        "companyId": 1,
        "email": "isabela.ponce@example.com",
        "phone": "+2223242526",
        "lastSignIn": "2023-11-22T22:22:00Z",
        "roleId": 2,
        "createdAt": "2023-08-15T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    },
    {
        "id": 21,
        "name": "Martin Rivas",
        "companyId": 1,
        "email": "martin.rivas@example.com",
        "phone": "+2324252627",
        "lastSignIn": "2024-08-18T18:18:00Z",
        "roleId": 2,
        "createdAt": "2024-05-22T00:00:00Z",
        "createdBy": "admin",
        "status": 2
    },
    {
        "id": 22,
        "name": "Camila Serrano",
        "companyId": 1,
        "email": "camila.serrano@example.com",
        "phone": "+2425262728",
        "lastSignIn": "2025-02-14T14:14:00Z",
        "roleId": 2,
        "createdAt": "2024-03-10T00:00:00Z",
        "createdBy": "admin",
        "status": 1
    }
]

    

def verify_token(token: str = Depends(oauth_scheme)):
    try:
        payload = verify_jwt(token)
        email: str = payload.get("sub")
        if not email:
            raise ValueError("Email no encontrado en el token")
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.get(
    "/users/{companyId}",
    response_model=Page[UserDTO],
    summary="Listar usuarios por compañía",
    description="Devuelve usuarios filtrados por companyId con paginación (page, limit)."
)
def get_users_by_company(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):    
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [user for user in fake_users if user["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))

@router.get("/assets/{companyId}/{userId}", response_model=UserDTO)
def get_user_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    userId: int = Path(..., description="ID del usuario"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    for user in fake_users:
        if user["companyId"] == companyId and user["id"] == userId:
            return user
    raise HTTPException(status_code=404, detail="Usuario no encontrado"
)