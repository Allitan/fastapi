from fastapi import APIRouter, Depends, HTTPException, status, Response, Path, Query, UploadFile, File
from fastapi.security import OAuth2PasswordBearer
from typing import List, Literal, Optional
from app.domains.dtos.domain_create_dto import CreateDomainDTO
from app.domains.dtos.domain_dto import DomainDTO
from app.domains.dtos.domain_update_dto import UpdateDomainDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
import openpyxl
from datetime import datetime
from fastapi_pagination import Page, paginate, Params

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_domains = [
    {
        "id": 1,
        "name": "www.forxite.com",
        "description": "Forxite main website",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-04-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1
    },
    {
        "id": 2,
        "name": "www.dominio2.com",
        "description": "Descripción del Dominio Dos",
        "isActive": False,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-05-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 6
    },
    {
        "id": 3,
        "name": "www.forxite.app",
        "description": "Admin panel for Forxite",
        "isActive": True,
        "createdAt": "2024-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-06-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1
    },
    {
        "id": 4,
        "name": "www.dominio4.com",
        "description": "Descripción del Dominio Cuatro",
        "isActive": True,
        "createdAt": "2024-04-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-07-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2
    },
    {
        "id": 5,
        "name": "www.dominio5.com",
        "description": "Descripción del Dominio Cinco",
        "isActive": False,
        "createdAt": "2023-05-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-08-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 3
    },
    {
        "id": 6,
        "name": "portal.ultrix.com",
        "description": "Ultrix user portal",
        "isActive": True,
        "createdAt": "2024-06-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-09-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1
    },
    {
        "id": 7,
        "name": "www.universaldomain7.com",
        "description": "Universal domain seven",
        "isActive": True,
        "createdAt": "2023-07-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-10-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1
    },
    {
        "id": 8,
        "name": "www.forxiteblog.com",
        "description": "Forxite blog website",
        "isActive": False,
        "createdAt": "2024-08-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-11-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1
    },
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
    "/{companyId}/domains",
    response_model=Page[DomainDTO],
    summary="Listar dominios por compañía",
    description="Devuelve dominios filtrados por companyId con paginación (page, limit)."
) 
def get_domains_by_company(
    companyId: int = Path(..., description= "ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(10, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [domain for domain in fake_domains if domain["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))


@router.get("/{companyId}/domains/{domainId}", response_model=DomainDTO)
def get_domain_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    domainId: int = Path(..., description="ID del dominio"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Dominio no encontrado")
    for domain in fake_domains:
        if domain["companyId"] == companyId and domain["id"] == domainId:
            return domain
    raise HTTPException(status_code=404, detail="Dominio no encontrado")


#Post para importar dominios desde un archivo Excel
@router.post("/{companyId}/domains/import", summary="Importar dominios desde Excel", description="Recibe un archivo Excel (.xlsx) con una columna de dominios y los inserta para la compañía especificada. Obtiene userId del token.")
def import_domains(
    companyId: int = Path(..., description="ID de la compañía"),
    file: UploadFile = File(..., description="Archivo Excel (.xlsx) con la lista de dominios en la primera columna"),
    token: dict = Depends(verify_token),
    debug: bool = Query(False, description="Si true, devuelve resumen (procesadas/omitidas) junto con los dominios"),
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
    new_domains = []
    processed = 0
    skipped_empty = 0
    skipped_duplicates = 0
    errors = []
    max_id = max((d["id"] for d in fake_domains), default=0)
    next_id = max_id + 1
    now_iso = datetime.utcnow().isoformat() + "Z"

    header_candidates = {"domain", "domains", "dominio", "dominios", "name", "nombre"}
    for idx, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        processed += 1
        if not row:
            skipped_empty += 1
            continue
        first = row[0]
        if first is None:
            skipped_empty += 1
            continue
        description = None
        if len(row) > 1 and row[1] is not None:
            try:
                desc = str(row[1]).replace('\u00A0', ' ')
                desc = ' '.join(desc.split()).strip()
                description = desc or None
            except Exception:
                description = None
        try:
            name = str(first).replace('\u00A0', ' ')
            name = ' '.join(name.split()).strip()
        except Exception as e:
            errors.append({"row": idx, "error": str(e)})
            continue
        if not name:
            skipped_empty += 1
            continue
        if idx == 1 and name.lower() in header_candidates:
            skipped_empty += 1
            continue

        exists = any(d for d in fake_domains if d["companyId"] == companyId and d["name"].lower() == name.lower())
        if exists:
            skipped_duplicates += 1
            continue

        domain_obj = {
            "id": next_id,
            "name": name,
            "description": description,
            "isActive": True,
            "createdAt": now_iso,
            "createdBy": str(user_id),
            "updatedAt": now_iso,
            "updatedBy": str(user_id),
            "companyId": companyId,
        }
        fake_domains.append(domain_obj)
        new_domains.append(domain_obj)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_domains and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron dominios nuevos en el archivo.")

    domains_payload = [DomainDTO(**d) for d in new_domains]
    summary = {
        "processed": processed,
        "added": len(new_domains),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "domains": domains_payload}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [d for d in fake_domains if d["companyId"] == companyId]
    page_obj = paginate(filtered, Params(page=params.page, size=limit))

    try:
        existing_ids = {item.id if hasattr(item, 'id') else item['id'] for item in page_obj.items}
    except Exception:
        existing_ids = {item['id'] for item in page_obj.items}

    to_append = [d for d in domains_payload if d.id not in existing_ids]
    if to_append:
        page_obj.items = list(page_obj.items) + to_append
        page_obj.items = page_obj.items[:limit]
        try:
            if hasattr(page_obj, 'meta') and hasattr(page_obj.meta, 'total'):
                page_obj.meta.total = getattr(page_obj.meta, 'total', 0) + len(to_append)
        except Exception:
            pass

    return page_obj


#POST para crear un nuevo dominio
@router.post("/{companyId}/domains", response_model=DomainDTO, status_code=201, summary="Crear un nuevo dominio")
def create_domain(
    companyId: int = Path(..., description="ID de la compañía"),
    payload_domain: CreateDomainDTO = None,
    token: dict = Depends(verify_token)
):
    user_id = token.get("userId") or token.get("user_id")
    if not user_id:
        sub = token.get("sub")
        if sub == "prueba@gmail.com":
            user_id = 2
        elif sub == "otro@ejemplo.com":
            user_id = 3
        else:
            user_id = "unknown"

    if payload_domain is None:
        raise HTTPException(status_code=400, detail="Body requerido")

    name = payload_domain.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="El campo 'name' es requerido")
    description = payload_domain.description.strip() if payload_domain.description else None
    is_active = bool(payload_domain.isActive) if payload_domain.isActive is not None else True 

    # validando si hay duplicados
    exists = any(d for d in fake_domains if d["companyId"] == companyId and d["name"].lower() == name.lower())
    if exists:
        raise HTTPException(status_code=400, detail="El dominio ya existe para esta compañía.")
    max_id = max((d["id"] for d in fake_domains), default=0)
    new_id = max_id + 1
    now_iso = datetime.utcnow().isoformat() + "Z"

    domain_obj = {
        "id": new_id,
        "name": name,
        "description": description,
        "isActive": is_active,
        "createdAt": now_iso,
        "createdBy": str(user_id),
        "updatedAt": now_iso,
        "updatedBy": str(user_id),
        "companyId": companyId
    }

    fake_domains.append(domain_obj) 
    return DomainDTO(**domain_obj)  


#PUT para actualizar un dominio existente
@router.put("/{companyId}/domains/{domainId}", response_model=DomainDTO, summary="Actualizar dominio")
def update_domain(
    companyId: int = Path(..., description="ID de la compañía"),
    domainId: int = Path(..., description="ID del dominio"),
    payload: UpdateDomainDTO = None,
    token: dict = Depends(verify_token)
):
    user_id = token.get("userId") or token.get("user_id")
    if not user_id:
        sub = token.get("sub")
        if sub == "prueba@gmail.com":
            user_id = 2
        elif sub == "otro@ejemplo.com":
            user_id = 3
        else:
            user_id = "unknown"

    if payload is None:
        raise HTTPException(status_code=400, detail="Body requerido")

    # encontrar dominio
    for d in fake_domains:
        if d["companyId"] == companyId and d["id"] == domainId:
            domain = d
            break
    else:
        raise HTTPException(status_code=404, detail="Dominio no encontrado")

    # si cambian nombre, validar no vacío y no duplicado
    if payload.name is not None:
        new_name = payload.name.strip()
        if not new_name:
            raise HTTPException(status_code=400, detail="El campo 'name' no puede quedar vacío")
        exists = any(
            x for x in fake_domains
            if x["companyId"] == companyId and x["name"].lower() == new_name.lower() and x["id"] != domainId
        )
        if exists:
            raise HTTPException(status_code=400, detail="Otro dominio con ese nombre ya existe para esta compañía")
        domain["name"] = new_name

    if payload.description is not None:
        domain["description"] = payload.description.strip() if payload.description else None

    if payload.isActive is not None:
        domain["isActive"] = bool(payload.isActive)

    now_iso = datetime.utcnow().isoformat() + "Z"
    domain["updatedAt"] = now_iso
    domain["updatedBy"] = str(user_id)

    return DomainDTO(**domain)


# DELETE para eliminar un dominio
@router.delete("/{companyId}/domains/{domainId}", status_code=204, summary="Eliminar dominio")
def delete_domain(
    companyId: int = Path(..., description="ID de la compañía"),
    domainId: int = Path(..., description="ID del dominio"),
    token: dict = Depends(verify_token)
):
    user_id = token.get("userId") or token.get("user_id")
    if not user_id:
        sub = token.get("sub")
        if sub == "prueba@gmail.com":
            user_id = 2
        elif sub == "otro@ejemplo.com":
            user_id = 3
        else:
            user_id = "unknown"

    if companyId == 0:
        raise HTTPException(status_code=404, detail="Dominio no encontrado")

    for idx, d in enumerate(fake_domains):
        if d["companyId"] == companyId and d["id"] == domainId:
            # opción: registrar auditoría antes de borrar (updatedAt/updatedBy)
            fake_domains.pop(idx)
            return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(status_code=404, detail="Dominio no encontrado")