from fastapi import APIRouter, Depends, HTTPException, status, Path, Query, UploadFile, File
from fastapi.security import OAuth2PasswordBearer
from typing import List, Literal
from app.social_networks.dtos.social_network_dto import SocialNetworkDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params
import openpyxl
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_social_networks = [
    {
        "id": 1,
        "name": "Red Social Uno",
        "description": "Descripción de la Red Social Uno",
        "isActive": True,
        "createdAt": "2025-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-01-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "url": "http://socialnetwork1.com/user",
        "nicknameUser": "user1"
    },
    {
        "id": 2,
        "name": "Red Social Dos",
        "description": "Descripción de la Red Social Dos",
        "isActive": False,
        "createdAt": "2025-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-02-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork2.com/user",
        "nicknameUser": "user2"
    },
    {
        "id": 3,
        "name": "Red Social Tres",
        "description": "Descripción de la Red Social Tres",
        "isActive": True,
        "createdAt": "2025-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-03-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "url": "http://socialnetwork3.com/user",
        "nicknameUser": "user3"
    },
    {
        "id": 4,
        "name": "Red Social Cuatro",
        "description": "Descripción de la Red Social Cuatro",
        "isActive": True,
        "createdAt": "2025-04-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-04-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 3,
        "url": "http://socialnetwork4.com/user",
        "nicknameUser": "user4"
    },
    {
        "id": 5,
        "name": "Red Social Cinco",
        "description": "Descripción de la Red Social Cinco",
        "isActive": False,
        "createdAt": "2025-05-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-05-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork5.com/user",
        "nicknameUser": "user5"
    },
    {
        "id": 6,
        "name": "Red Social Seis",
        "description": "Descripción de la Red Social Seis",
        "isActive": True,
        "createdAt": "2025-06-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-06-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork6.com/user",
        "nicknameUser": "user6"
    },
    {
        "id": 7,
        "name": "Red Social Siete",
        "description": "Descripción de la Red Social Siete",
        "isActive": True,
        "createdAt": "2025-07-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-07-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork7.com/user",
        "nicknameUser": "user7"
    },
    {
        "id": 8,
        "name": "Red Social Ocho",
        "description": "Descripción de la Red Social Ocho",
        "isActive": False,
        "createdAt": "2025-08-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-08-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork8.com/user",
        "nicknameUser": "user8"
    },
    {
        "id": 9,
        "name": "Red Social Nueve",
        "description": "Descripción de la Red Social Nueve",
        "isActive": True,
        "createdAt": "2025-09-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-09-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork9.com/user",
        "nicknameUser": "user9"
    },
    {
        "id": 10,
        "name": "Red Social Diez",
        "description": "Descripción de la Red Social Diez",
        "isActive": True,
        "createdAt": "2025-10-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-10-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork10.com/user",
        "nicknameUser": "user10"
    },
    {
        "id": 11,
        "name": "Red Social Once",
        "description": "Descripción de la Red Social Once",
        "isActive": False,
        "createdAt": "2025-11-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-11-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork11.com/user",
        "nicknameUser": "user11"
    },
    {
        "id": 12,
        "name": "Red Social Doce",
        "description": "Descripción de la Red Social Doce",
        "isActive": True,
        "createdAt": "2025-12-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-12-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork12.com/user",
        "nicknameUser": "user12"
    },
    {
        "id": 13,
        "name": "Red Social Trece",
        "description": "Descripción de la Red Social Trece",
        "isActive": True,
        "createdAt": "2025-12-15T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-12-16T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork13.com/user",
        "nicknameUser": "user13"
    },
    {
        "id": 14,
        "name": "Red Social Catorce",
        "description": "Descripción de la Red Social Catorce",
        "isActive": False,
        "createdAt": "2025-12-20T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-12-21T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork14.com/user",
        "nicknameUser": "user14"
    },
    {
        "id": 15,
        "name": "Red Social Quince",
        "description": "Descripción de la Red Social Quince",
        "isActive": True,
        "createdAt": "2025-12-25T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2025-12-26T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "http://socialnetwork15.com/user",
        "nicknameUser": "user15"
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
    "/{companyId}/social-networks",
    response_model=Page[SocialNetworkDTO],
    summary="Listar redes sociales por compañía",
    description="Devuelve redes sociales filtradas por companyId con paginación (page, limit)."
)
def get_social_networks_by_company(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [sn for sn in fake_social_networks if sn["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))
 
    
@router.get("/{companyId}/social-networks/{social_network_id}", response_model=SocialNetworkDTO)
def get_social_network_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    social_network_id: int = Path(..., description="ID de la red social"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Red social no encontrada")
    for sn in fake_social_networks:
        if sn["companyId"] == companyId and sn["id"] == social_network_id:
            return sn
    raise HTTPException(status_code=404, detail="Red social no encontrada")    


# post para importar social networks desde un archivo Excel
@router.post("/{companyId}/social-networks/import", summary="Importar redes sociales desde Excel", description="Recibe un archivo Excel (.xlsx) con filas: nicknameUser, url, name. Inserta para la compañía.")
def import_social_networks(
    companyId: int = Path(..., description="ID de la compañía"),
    file: UploadFile = File(..., description="Archivo Excel (.xlsx) con la lista de redes sociales (nicknameUser en la primera columna)."),
    token: dict = Depends(verify_token),
    debug: bool = Query(False, description="Si true, devuelve resumen (procesadas/omitidas) junto con los registros"),
    params: Params = Depends(),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
):
    payload = token

    user_id = payload.get("userId") or payload.get("user_id")
    if not user_id:
        sub = payload.get("sub")
        if sub == "prueba@gmail.com":
            user_id = 2
        elif sub == "otro@ejemplo.com":
            user_id = 3
        else:
            user_id = "unknown"

    if not (file.filename.endswith(".xlsx") or (file.content_type and "spreadsheet" in file.content_type)):
        raise HTTPException(status_code=400, detail="Se requiere un archivo .xlsx")

    try:
        file.file.seek(0)
        wb = openpyxl.load_workbook(filename=file.file, read_only=True)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al leer el archivo Excel: {e}")

    sheet = wb.active
    new_sns = []
    processed = 0
    skipped_empty = 0
    skipped_duplicates = 0
    errors = []

    max_id = max((s["id"] for s in fake_social_networks), default=0)
    next_id = max_id + 1

    now_iso = datetime.utcnow().isoformat() + "Z"
    header_candidates = {
        "nickname",
        "nicknameuser",
        "nickname_user",
        "apodo",
        "usuario",
        "user",
        "url",
        "enlace",
        "direccion",
        "sitio",
        "link",
        "name",
        "nombre",
        "tipo",
        "nombre_red",
    }
    description_headers = {"description", "descripcion", "desc"}

    for idx, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        processed += 1
        if not row:
            skipped_empty += 1
            continue
        raw_nick = row[0] if len(row) > 0 else None
        if raw_nick is None:
            skipped_empty += 1
            continue
        try:
            nickname = str(raw_nick).replace('\u00A0',' ')
            nickname = ' '.join(nickname.split()).strip()
        except Exception as e:
            errors.append({"row": idx, "error": str(e)})
            continue
        # skip header row if first cell looks like a column title
        if idx == 1 and nickname.lower() in header_candidates:
            skipped_empty += 1
            continue
        if not nickname:
            skipped_empty += 1
            continue

        url = None
        name = None
        if len(row) > 1 and row[1] is not None:
            url = str(row[1]).strip()
        if len(row) > 2 and row[2] is not None:
            name = str(row[2]).strip()
        description = None
        if len(row) > 3 and row[3] is not None:
            try:
                description = str(row[3]).strip()
            except Exception:
                description = None

        exists = any(s for s in fake_social_networks if s["companyId"] == companyId and s["nicknameUser"].lower() == nickname.lower())
        if exists:
            skipped_duplicates += 1
            continue

        sn = {
            "id": next_id,
            "name": name or "",
            "description": description or None,
            "isActive": True,
            "createdAt": now_iso,
            "createdBy": str(user_id),
            "updatedAt": now_iso,
            "updatedBy": str(user_id),
            "companyId": companyId,
            "url": url or "",
            "nicknameUser": nickname,
        }
        fake_social_networks.append(sn)
        new_sns.append(sn)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_sns and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron registros nuevos en el archivo.")

    summary = {
        "processed": processed,
        "added": len(new_sns),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "social_networks": new_sns}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [s for s in fake_social_networks if s["companyId"] == companyId]
    page_obj = paginate(filtered, Params(page=params.page, size=limit))

    try:
        existing_ids = {item.id if hasattr(item, 'id') else item['id'] for item in page_obj.items}
    except Exception:
        existing_ids = {item['id'] for item in page_obj.items}

    sns_payload = [SocialNetworkDTO(**s) for s in new_sns]
    to_append = [s for s in sns_payload if s.id not in existing_ids]
    if to_append:
        page_obj.items = list(page_obj.items) + to_append
        page_obj.items = page_obj.items[:limit]
        try:
            if hasattr(page_obj, 'meta') and hasattr(page_obj.meta, 'total'):
                page_obj.meta.total = getattr(page_obj.meta, 'total', 0) + len(to_append)
        except Exception:
            pass

    return page_obj