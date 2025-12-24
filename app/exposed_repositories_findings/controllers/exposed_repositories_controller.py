from fastapi import APIRouter, Depends, HTTPException, status, Path, Query, UploadFile, File
from fastapi.security import OAuth2PasswordBearer
from app.exposed_repositories_findings.dtos.exposed_repositories_dto import ExposedRepositoriesDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params
import openpyxl
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_exposed_repositories = [
    {
        "id": 1,
        "name": "Repo expuesto 1",
        "description": "Repositorio público con información sensible",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "author": "dev1",
        "clientName": "Cliente A",
        "url": "https://github.com/clienteA/repo1",
    },
    {
        "id": 2,
        "name": "Repo expuesto 2",
        "description": "Otro repositorio público",
        "isActive": False,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "author": "dev2",
        "clientName": "Cliente B",
        "url": "https://github.com/clienteB/repo2",
    },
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
    "/{companyId}/exposed-repositories",
    response_model=Page[ExposedRepositoriesDTO],
    summary="Listar exposed repositories por compañía",
    description="Devuelve repositorios expuestos filtrados por companyId con paginación (page, limit)."
)
def get_exposed_repositories(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [c for c in fake_exposed_repositories if c["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))


@router.get("/{companyId}/exposed-repositories/{itemId}", response_model=ExposedRepositoriesDTO)
def get_exposed_repository_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    itemId: int = Path(..., description="ID del recurso"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Recurso no encontrado")
    for c in fake_exposed_repositories:
        if c["companyId"] == companyId and c["id"] == itemId:
            return c
    raise HTTPException(status_code=404, detail="Recurso no encontrado")


# POST para importar exposed repositories desde un archivo Excel
@router.post("/{companyId}/exposed-repositories/import", summary="Importar exposed repositories desde Excel", description="Recibe un archivo Excel (.xlsx) con filas: name, author, clientName, url, description (opcional). Inserta para la compañía.")
def import_exposed_repositories(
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

    max_id = max((i["id"] for i in fake_exposed_repositories), default=0)
    next_id = max_id + 1
    now_iso = datetime.utcnow().isoformat() + "Z"
    header_candidates = {"name", "nombre", "author", "autor", "clientname", "cliente", "client", "url", "direccion", "description"}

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

        author = None
        clientName = None
        url = None
        description = None

        if len(row) > 1 and row[1] is not None:
            author = str(row[1]).strip()
        if len(row) > 2 and row[2] is not None:
            clientName = str(row[2]).strip()
        if len(row) > 3 and row[3] is not None:
            url = str(row[3]).strip()
        if len(row) > 4 and row[4] is not None:
            description = str(row[4]).strip()

        if not url:
            skipped_empty += 1
            continue

        exists = any(i for i in fake_exposed_repositories if i["companyId"] == companyId and i.get("url", "").lower() == (url or "").lower())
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
            "author": author or "",
            "clientName": clientName or "",
            "url": url or "",
        }
        fake_exposed_repositories.append(item)
        new_items.append(item)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_items and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron registros nuevos en el archivo.")

    payload = [ExposedRepositoriesDTO(**i) for i in new_items]
    summary = {
        "processed": processed,
        "added": len(new_items),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "exposed_repositories": payload}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [i for i in fake_exposed_repositories if i["companyId"] == companyId]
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
