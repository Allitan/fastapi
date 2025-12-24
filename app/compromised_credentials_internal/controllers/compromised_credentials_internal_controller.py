from fastapi import APIRouter, Depends, HTTPException, status, Path, Query, UploadFile, File
from fastapi.security import OAuth2PasswordBearer
from app.compromised_credentials_internal.dtos.compromised_credentials_internal_dto import CompromisedCredentialsInternalDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params
import openpyxl
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_compromised_credentials_internal = [
    {
        "id": 1,
        "name": "Credenciales filtradas 1",
        "description": "Usuario y contraseña internos",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "userName": "usuario1",
        "password": "p@ssw0rd",
        "detectionInternal": 3,
    },
    {
        "id": 2,
        "name": "Credenciales filtradas 2",
        "description": "Otra cuenta interna",
        "isActive": False,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "userName": "usuario2",
        "password": "contraseña123",
        "detectionInternal": 1,
    },
    {
        "id": 3,
        "name": "Credenciales filtradas 3",
        "description": "Cuenta de prueba",
        "isActive": True,
        "createdAt": "2024-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-03-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "userName": "testuser",
        "password": "testpass",
        "detectionInternal": 0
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
    "/{companyId}/compromised-credentials-internal",
    response_model=Page[CompromisedCredentialsInternalDTO],
    summary="Listar compromised credentials internal por compañía",
    description="Devuelve credenciales comprometidas internas filtradas por companyId con paginación (page, limit)."
)
def get_compromised_credentials_internal(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [c for c in fake_compromised_credentials_internal if c["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))


@router.get("/{companyId}/compromised-credentials-internal/{itemId}", response_model=CompromisedCredentialsInternalDTO)
def get_compromised_credentials_internal_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    itemId: int = Path(..., description="ID del recurso"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Recurso no encontrado")
    for c in fake_compromised_credentials_internal:
        if c["companyId"] == companyId and c["id"] == itemId:
            return c
    raise HTTPException(status_code=404, detail="Recurso no encontrado")


# POST para importar compromised credentials internal desde un archivo Excel
@router.post("/{companyId}/compromised-credentials-internal/import", summary="Importar compromised credentials internal desde Excel", description="Recibe un archivo Excel (.xlsx) con filas: name, userName, password, detectionInternal, description (opcional). Inserta para la compañía.")
def import_compromised_credentials_internal(
    companyId: int = Path(..., description="ID de la compañía"),
    file: UploadFile = File(..., description="Archivo Excel (.xlsx) con la lista (name en la primera columna)."),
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
    new_items = []
    processed = 0
    skipped_empty = 0
    skipped_duplicates = 0
    errors = []

    max_id = max((i["id"] for i in fake_compromised_credentials_internal), default=0)
    next_id = max_id + 1
    now_iso = datetime.utcnow().isoformat() + "Z"
    header_candidates = {"name", "nombre", "username", "user", "usuario", "userName".lower(), "password", "contraseña", "detectioninternal", "detection_internal", "detectioninternal", "detection", "description"}

    for idx, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        processed += 1
        if not row:
            skipped_empty += 1
            continue
        raw_name = row[0] if len(row) > 0 else None
        if raw_name is None:
            skipped_empty += 1
            continue
        try:
            name = str(raw_name).replace('\u00A0',' ')
            name = ' '.join(name.split()).strip()
        except Exception as e:
            errors.append({"row": idx, "error": str(e)})
            continue

        if idx == 1 and name.lower() in header_candidates:
            skipped_empty += 1
            continue
        if not name:
            skipped_empty += 1
            continue

        userName = None
        password = None
        detectionInternal = 0
        description = None

        if len(row) > 1 and row[1] is not None:
            userName = str(row[1]).strip()
        if len(row) > 2 and row[2] is not None:
            password = str(row[2]).strip()
        if len(row) > 3 and row[3] is not None:
            try:
                detectionInternal = int(row[3])
            except Exception:
                try:
                    detectionInternal = int(float(row[3]))
                except Exception:
                    detectionInternal = 0
        if len(row) > 4 and row[4] is not None:
            description = str(row[4]).strip()

        if not userName:
            skipped_empty += 1
            continue

        exists = any(i for i in fake_compromised_credentials_internal if i["companyId"] == companyId and i.get("userName", "").lower() == (userName or "").lower())
        if exists:
            skipped_duplicates += 1
            continue

        item = {
            "id": next_id,
            "name": name,
            "description": description or None,
            "isActive": True,
            "createdAt": now_iso,
            "createdBy": str(user_id),
            "updatedAt": now_iso,
            "updatedBy": str(user_id),
            "companyId": companyId,
            "userName": userName or "",
            "password": password or "",
            "detectionInternal": detectionInternal,
        }
        fake_compromised_credentials_internal.append(item)
        new_items.append(item)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_items and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron registros nuevos en el archivo.")

    payload = [CompromisedCredentialsInternalDTO(**i) for i in new_items]
    summary = {
        "processed": processed,
        "added": len(new_items),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "compromised_credentials_internal": payload}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [i for i in fake_compromised_credentials_internal if i["companyId"] == companyId]
    page_obj = paginate(filtered, Params(page=params.page, size=limit))

    try:
        existing_ids = {item.id if hasattr(item, 'id') else item['id'] for item in page_obj.items}
    except Exception:
        existing_ids = {item['id'] for item in page_obj.items}

    to_append = [i for i in payload if (i.id if hasattr(i, 'id') else i['id']) not in existing_ids]
    if to_append:
        page_obj.items = list(page_obj.items) + to_append
        page_obj.items = page_obj.items[:limit]
        try:
            if hasattr(page_obj, 'meta') and hasattr(page_obj.meta, 'total'):
                page_obj.meta.total = getattr(page_obj.meta, 'total', 0) + len(to_append)
        except Exception:
            pass

    return page_obj
