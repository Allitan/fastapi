from fastapi import APIRouter, Depends, HTTPException, status, Path, Query, UploadFile, File
from fastapi.security import OAuth2PasswordBearer
from typing import List, Literal
from app.repositories.dtos.repository_dto import RepositoryDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params
import openpyxl
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_repositories = [
    {
        "id": 1,
        "name": "Repositorio Uno",
        "description": "Descripción del Repositorio Uno",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "url": "https://example.com/repo1"
    },
    {
        "id": 2,
        "name": "Repositorio Dos",
        "description": "Descripción del Repositorio Dos",
        "isActive": False,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 6,
        "url": "https://example.com/repo2"
    },
    {
        "id": 3,
        "name": "Repositorio Tres",
        "description": "Descripción del Repositorio Tres",
        "isActive": True,
        "createdAt": "2024-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-03-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "url": "https://example.com/repo3"
    },
    {
        "id": 4,
        "name": "Repositorio Cuatro",
        "description": "Descripción del Repositorio Cuatro",
        "isActive": True,
        "createdAt": "2024-04-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-04-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "url": "https://example.com/repo4"
    },
    {
        "id": 5,
        "name": "Repositorio Cinco",
        "description": "Descripción del Repositorio Cinco",
        "isActive": False,
        "createdAt": "2023-05-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-05-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 3,
        "url": "https://example.com/repo5"
    }
]    


def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = verify_jwt(token)
        return payload
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
@router.get(
    "/{companyId}/repositories",
    response_model=Page[RepositoryDTO],
    summary="Listar repositorios por compañía",
    description="Devuelve repositorios filtrados por companyId con paginación (page, limit)."
)
def get_repositories_by_company(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
): 
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [repo for repo in fake_repositories if repo["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))


@router.get("/{companyId}/repositories/{repositoryId}", response_model=RepositoryDTO)
def get_repository_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    repositoryId: int = Path(..., description="ID del repositorio"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Repositorio no encontrado")
    for repo in fake_repositories:
        if repo["companyId"] == companyId and repo["id"] == repositoryId:
            return repo
    raise HTTPException(status_code=404, detail="Repositorio no encontrado")    


# Post para importar repositorios desde un archivo Excel
@router.post("/{companyId}/repositories/import", summary="Importar repositorios desde Excel", description="Recibe un archivo Excel (.xlsx) con filas: name, url, description (opcional). Inserta los repositorios para la compañía especificada.")
def import_repositories(
    companyId: int = Path(..., description="ID de la compañía"),
    file: UploadFile = File(..., description="Archivo Excel (.xlsx) con la lista de repositorios (name en la primera columna)."),
    token: dict = Depends(verify_token),
    debug: bool = Query(False, description="Si true, devuelve resumen (procesadas/omitidas) junto con los repositorios"),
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
    new_repos = []
    processed = 0
    skipped_empty = 0
    skipped_duplicates = 0
    errors = []

    max_id = max((r["id"] for r in fake_repositories), default=0)
    next_id = max_id + 1
    now_iso = datetime.utcnow().isoformat() + "Z"
    header_candidates = {"name", "nombre", "url", "description", "descripcion"}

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
        # skip header row if first cell looks like a column title
        if idx == 1 and name.lower() in header_candidates:
            skipped_empty += 1
            continue
        if not name:
            skipped_empty += 1
            continue

        url = None
        description = None
        if len(row) > 1 and row[1] is not None:
            url = str(row[1]).strip()
        if len(row) > 2 and row[2] is not None:
            description = str(row[2]).strip()

        if url:
            exists = any(r for r in fake_repositories if r["companyId"] == companyId and r.get("url", "").lower() == url.lower())
        else:
            exists = any(r for r in fake_repositories if r["companyId"] == companyId and r["name"].lower() == name.lower())
        if exists:
            skipped_duplicates += 1
            continue

        repo = {
            "id": next_id,
            "name": name,
            "description": description or None,
            "isActive": True,
            "createdAt": now_iso,
            "createdBy": str(user_id),
            "updatedAt": now_iso,
            "updatedBy": str(user_id),
            "companyId": companyId,
            "url": url or "",
        }
        fake_repositories.append(repo)
        new_repos.append(repo)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_repos and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron repositorios nuevos en el archivo.")

    repos_payload = [RepositoryDTO(**r) for r in new_repos]
    summary = {
        "processed": processed,
        "added": len(new_repos),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "repositories": repos_payload}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [r for r in fake_repositories if r["companyId"] == companyId]
    page_obj = paginate(filtered, Params(page=params.page, size=limit))

    try:
        existing_ids = {item.id if hasattr(item, 'id') else item['id'] for item in page_obj.items}
    except Exception:
        existing_ids = {item['id'] for item in page_obj.items}

    to_append = [r for r in repos_payload if r.id not in existing_ids]
    if to_append:
        page_obj.items = list(page_obj.items) + to_append
        page_obj.items = page_obj.items[:limit]
        try:
            if hasattr(page_obj, 'meta') and hasattr(page_obj.meta, 'total'):
                page_obj.meta.total = getattr(page_obj.meta, 'total', 0) + len(to_append)
        except Exception:
            pass

    return page_obj