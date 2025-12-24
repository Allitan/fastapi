from  fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from fastapi.security import OAuth2PasswordBearer
from app.social_media.dtos.social_media_dto import SocialMediaDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params
from fastapi import UploadFile, File
import openpyxl
from datetime import datetime
from typing import List
from fastapi import Query

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_social_medias = [
    {
        "id": 1,
        "name": "Facebook",
        "description": "",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client A",
        "companyId": 1,
        "url": "http://socialmedia1.com/profile",
        "type": "Facebook"
    },
    {
        "id": 2,
        "name": "Twitter",
        "description": "",
        "isActive": True,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client B",
        "companyId": 2,
        "url": "http://socialmedia2.com/profile",
        "type": "Twitter"
    },
    {
        "id": 3,
        "name": "Instagram",
        "description": "",
        "isActive": True,
        "createdAt": "2024-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-03-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client C",
        "companyId": 1,
        "url": "http://socialmedia3.com/profile",
        "type": "Instagram"
    },
    {
        "id": 4,
        "name": "LinkedIn",
        "description": "",
        "isActive": True,
        "createdAt": "2024-04-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-04-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client D",
        "companyId": 3,
        "url": "http://socialmedia4.com/profile",
        "type": "LinkedIn"
    },
    {
        "id": 5,
        "name": "Snapchat",
        "description": "",
        "isActive": False,
        "createdAt": "2023-05-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-05-02T00:00:02Z",
        "updatedBy": "admin",
        "client": "Client E",
        "companyId": 2,
        "url": "http://socialmedia5.com/profile",
        "type": "Snapchat"
    },
    {
        "id": 6,
        "name": "TikTok",
        "description": "",
        "isActive": True,
        "createdAt": "2024-06-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-06-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client F",
        "companyId": 3,
        "url": "http://socialmedia6.com/profile",
        "type": "TikTok"
    },
    {
        "id": 7,
        "name": "Reddit",
        "description": "",
        "isActive": True,
        "createdAt": "2023-07-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-07-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client G",
        "companyId": 1,
        "url": "http://socialmedia7.com/profile",
        "type": "Reddit"
    },
    {
        "id": 8,
        "name": "Pinterest",
        "description": "",
        "isActive": True,
        "createdAt": "2024-08-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-08-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client H",
        "companyId": 2,
        "url": "http://socialmedia8.com/profile",
        "type": "Pinterest"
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
    "/{companyId}/social-media",
    response_model=Page[SocialMediaDTO],
    summary="Listar medios sociales por compañía",
    description="Devuelve medios sociales filtrados por companyId con paginación (page, limit)."
)
def get_social_medias(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in [10, 20, 50]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="El tamaño de página debe ser 10, 20 o 50"
        )  
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [sm for sm in fake_social_medias if sm["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))


@router.get("/{companyId}/social-media/{social_media_id}", response_model=SocialMediaDTO)
def get_social_media_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    social_media_id: int = Path(..., description="ID del medio social"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Medio social no encontrado")
    for sm in fake_social_medias:
        if sm["companyId"] == companyId and sm["id"] == social_media_id:
            return sm
    raise HTTPException(status_code=404, detail="Medio social no encontrado")

# post para importar social media desde un archivo Excel
@router.post("/{companyId}/social-media/import", summary="Importar social media desde Excel", description="Recibe un archivo Excel (.xlsx) con filas: client, url, type. Inserta para la compañía.")
def import_social_media(
    companyId: int = Path(..., description="ID de la compañía"),
    file: UploadFile = File(..., description="Archivo Excel (.xlsx) con la lista de social media (client en la primera columna)."),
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
    new_sms = []
    processed = 0
    skipped_empty = 0
    skipped_duplicates = 0
    errors = []

    max_id = max((s["id"] for s in fake_social_medias), default=0)
    next_id = max_id + 1

    now_iso = datetime.utcnow().isoformat() + "Z"
    header_candidates = {"client", "cliente", "url", "type", "tipo", "name", "nombre"}

    for idx, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        processed += 1
        if not row:
            skipped_empty += 1
            continue
        raw_client = row[0] if len(row) > 0 else None
        if raw_client is None:
            skipped_empty += 1
            continue
        try:
            client = str(raw_client).replace('\u00A0',' ')
            client = ' '.join(client.split()).strip()
        except Exception as e:
            errors.append({"row": idx, "error": str(e)})
            continue
        # skip header row if first cell looks like a column title
        if idx == 1 and client.lower() in header_candidates:
            skipped_empty += 1
            continue
        if not client:
            skipped_empty += 1
            continue

        url = None
        type_ = None
        if len(row) > 1 and row[1] is not None:
            url = str(row[1]).strip()
        if len(row) > 2 and row[2] is not None:
            type_ = str(row[2]).strip()

        exists = any(s for s in fake_social_medias if s["companyId"] == companyId and s["client"].lower() == client.lower())
        if exists:
            skipped_duplicates += 1
            continue

        sm = {
            "id": next_id,
            "name": type_ or "",
            "description": None,
            "isActive": True,
            "createdAt": now_iso,
            "createdBy": str(user_id),
            "updatedAt": now_iso,
            "updatedBy": str(user_id),
            "client": client,
            "companyId": companyId,
            "url": url or "",
            "type": type_ or "",
        }
        fake_social_medias.append(sm)
        new_sms.append(sm)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_sms and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron registros nuevos en el archivo.")

    summary = {
        "processed": processed,
        "added": len(new_sms),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "social_media": new_sms}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [s for s in fake_social_medias if s["companyId"] == companyId]
    page_obj = paginate(filtered, Params(page=params.page, size=limit))

    try:
        existing_ids = {item.id if hasattr(item, 'id') else item['id'] for item in page_obj.items}
    except Exception:
        existing_ids = {item['id'] for item in page_obj.items}

    sms_payload = [SocialMediaDTO(**s) for s in new_sms]
    to_append = [s for s in sms_payload if s.id not in existing_ids]
    if to_append:
        page_obj.items = list(page_obj.items) + to_append
        # Trim items to the requested page size so frontend sees exactly `limit` items
        page_obj.items = page_obj.items[:limit]
        try:
            if hasattr(page_obj, 'meta') and hasattr(page_obj.meta, 'total'):
                page_obj.meta.total = getattr(page_obj.meta, 'total', 0) + len(to_append)
        except Exception:
            pass

    return page_obj