from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from fastapi.security import OAuth2PasswordBearer
from typing import List, Literal
from app.apps.dtos.app_dto import AppDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params
import openpyxl
from fastapi import UploadFile, File
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_apps = [
    {
        "id": 1,
        "name": "App Uno",
        "description": "Descripción de la App Uno",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.appuno",
        "url": "http://example.com/appuno"
    },
    {
        "id": 2,
        "name": "App Dos",
        "description": "Descripción de la App Dos",
        "isActive": False,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 6,
        "packageName": "com.example.appdos",
        "url": "http://example.com/appdos"
    },
    {
        "id": 3,
        "name": "App Tres",
        "description": "Descripción de la App Tres",
        "isActive": True,
        "createdAt": "2024-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-03-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.apptres",
        "url": "http://example.com/apptres"
    },
    {
        "id": 4,
        "name": "App Cuatro",
        "description": "Descripción de la App Cuatro",
        "isActive": True,
        "createdAt": "2024-04-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-04-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.appcuatro",
        "url": "http://example.com/appcuatro"
    },
    {
        "id": 5,
        "name": "App Cinco",
        "description": "Descripción de la App Cinco",
        "isActive": False,
        "createdAt": "2023-05-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-05-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.appcinco",
        "url": "http://example.com/appcinco"
    },
    {
        "id": 6,
        "name": "App Seis",
        "description": "Descripción de la App Seis",
        "isActive": True,
        "createdAt": "2024-06-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-06-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.appseis",
        "url": "http://example.com/appseis"
    },
    {
        "id": 7,
        "name": "App Siete",
        "description": "Descripción de la App Siete",
        "isActive": False,
        "createdAt": "2023-07-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-07-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.appsiete",
        "url": "http://example.com/appsiete"
    },
    {
        "id": 8,
        "name": "App Ocho",
        "description": "Descripción de la App Ocho",
        "isActive": True,
        "createdAt": "2024-08-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-08-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.appocho",
        "url": "http://example.com/appocho"
    },
    {
        "id": 9,
        "name": "App Nueve",
        "description": "Descripción de la App Nueve",
        "isActive": False,
        "createdAt": "2023-09-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-09-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.appnueve",
        "url": "http://example.com/appnueve"
    },
    {
        "id": 10,
        "name": "App Diez",
        "description": "Descripción de la App Diez",
        "isActive": True,
        "createdAt": "2024-10-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-10-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.appdiez",
        "url": "http://example.com/appdiez"
    },
    {
        "id": 11,
        "name": "App Once",
        "description": "Descripción de la App Once",
        "isActive": False,
        "createdAt": "2023-11-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-11-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.apponce",
        "url": "http://example.com/apponce"
    },
    {
        "id": 12,
        "name": "App Doce",
        "description": "Descripción de la App Doce",
        "isActive": True,
        "createdAt": "2024-12-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-12-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.appdoce",
        "url": "http://example.com/appdoce"
    },
    {
        "id": 13,
        "name": "App Trece",
        "description": "Descripción de la App Trece",
        "isActive": False,
        "createdAt": "2023-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-03-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "packageName": "com.example.apptrece",
        "url": "http://example.com/apptrece"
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
    "/{companyId}/apps",
    response_model=Page[AppDTO],
    summary="Listar apps por compañía",
    description="Devuelve aplicaciones filtradas por companyId con paginación (page, limit)."
)
def get_apps_by_company(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [app for app in fake_apps if app["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))

@router.get("/{companyId}/apps/{appId}", response_model=AppDTO)
def get_app_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    appId: int = Path(..., description="ID de la aplicación"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Aplicación no encontrada")
    for app in fake_apps:
        if app["companyId"] == companyId and app["id"] == appId:
            return app
    raise HTTPException(status_code=404, detail="Aplicación no encontrada")

#Post para importar apps desde un archivo Excel
@router.post("/{companyId}/apps/import", summary="Importar apps desde Excel", description="Recibe un archivo Excel (.xlsx) con filas que contienen: nombre, packageName (opcional), url (opcional). Inserta las apps para la compañía especificada.")
def import_apps(
    companyId: int = Path(..., description="ID de la compañía"),
    file: UploadFile = File(..., description="Archivo Excel (.xlsx) con la lista de apps (nombre en la primera columna)."),
    token: dict = Depends(verify_token),
    debug: bool = Query(False, description="Si true, devuelve resumen (procesadas/omitidas) junto con las apps"),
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
    new_apps = []
    processed = 0
    skipped_empty = 0
    skipped_duplicates = 0
    errors = []

    max_id = max((a["id"] for a in fake_apps), default=0)
    next_id = max_id + 1
    now_iso = datetime.utcnow().isoformat() + "Z"
    header_candidates = {"name", "nombre", "package", "packagename", "package_name", "url"}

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
            name = str(raw_name).replace('\u00A0', ' ')
            name = ' '.join(name.split()).strip()
        except Exception as e:
            errors.append({"row": idx, "error": str(e)})
            continue
        # skip header row if first cell looks like a column title
        if idx == 1 and name.lower() in header_candidates:
            skipped_empty += 1
            continue
        if not name:
            skipped_empty += 1
            continue

        package = None
        url = None
        if len(row) > 1 and row[1] is not None:
            package = str(row[1]).strip()
        if len(row) > 2 and row[2] is not None:
            url = str(row[2]).strip()

        exists = any(a for a in fake_apps if a["companyId"] == companyId and a["name"].lower() == name.lower())
        if exists:
            skipped_duplicates += 1
            continue

        app_obj = {
            "id": next_id,
            "name": name,
            "description": None,
            "isActive": True,
            "createdAt": now_iso,
            "createdBy": str(user_id),
            "updatedAt": now_iso,
            "updatedBy": str(user_id),
            "companyId": companyId,
            "packageName": package or "",
            "url": url or "",
        }
        fake_apps.append(app_obj)
        new_apps.append(app_obj)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_apps and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron apps nuevas en el archivo.")

    apps_payload = [AppDTO(**a) for a in new_apps]
    summary = {
        "processed": processed,
        "added": len(new_apps),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "apps": apps_payload}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [a for a in fake_apps if a["companyId"] == companyId]
    page_obj = paginate(filtered, Params(page=params.page, size=limit))

    try:
        existing_ids = {item.id if hasattr(item, 'id') else item['id'] for item in page_obj.items}
    except Exception:
        existing_ids = {item['id'] for item in page_obj.items}

    to_append = [a for a in apps_payload if a.id not in existing_ids]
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