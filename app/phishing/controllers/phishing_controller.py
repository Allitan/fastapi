from fastapi import APIRouter, Depends, HTTPException, status, Path, Query, UploadFile, File
from fastapi.security import OAuth2PasswordBearer
from app.phishing.dtos.phishing_dto import PhishingDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params
import openpyxl
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_phishings = [
    {
        "id": 1,
        "name": "Phishing 1",
        "description": "",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client A",
        "type": "Website",
        "brand": "Marca Uno",
        "companyId": 1,
        "url": "http://phishing1.com"
    },
    {
        "id": 2,
        "name": "Phishing 2",
        "description": "",
        "isActive": True,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client B",
        "type": "Email",
        "brand": "Marca Dos",
        "companyId": 2,
        "url": "http://phishing2.com"
    },
    {
        "id": 3,
        "name": "Phishing 3",
        "description": "",
        "isActive": True,
        "createdAt": "2024-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-03-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client C",
        "type": "Website",
        "brand": "Marca Tres",
        "companyId": 1,
        "url": "http://phishing3.com"
    },
    {
        "id": 4,
        "name": "Phishing 4",
        "description": "",
        "isActive": True,
        "createdAt": "2024-04-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-04-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client D",
        "type": "Email",
        "brand": "Marca Cuatro",
        "companyId": 3,
        "url": "http://phishing4.com"
    },
    {
        "id": 5,
        "name": "Phishing 5",
        "description": "",
        "isActive": False,
        "createdAt": "2023-05-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-05-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client E",
        "type": "Website",
        "brand": "Marca Cinco",
        "companyId": 2,
        "url": "http://phishing5.com"
    },
    {
        "id": 6,
        "name": "Phishing 6",
        "description": "",
        "isActive": True,
        "createdAt": "2024-06-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-06-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client F",
        "type": "Website",
        "brand": "Marca Seis",
        "companyId": 1,
        "url": "http://phishing6.com"
    },
    {
        "id": 7,
        "name": "Phishing 7",
        "description": "",
        "isActive": True,
        "createdAt": "2023-07-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-07-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client G",
        "type": "Email",
        "brand": "Marca Siete",
        "companyId": 3,
        "url": "http://phishing7.com"
    },
    {
        "id": 8,
        "name": "Phishing 8",
        "description": "",
        "isActive": False,
        "createdAt": "2024-08-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-08-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client H",
        "type": "Website",
        "brand": "Marca Ocho",
        "companyId": 2,
        "url": "http://phishing8.com"
    },
    {
        "id": 9,
        "name": "Phishing 9",
        "description": "",
        "isActive": True,
        "createdAt": "2024-09-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-09-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client I",
        "type": "Website",
        "brand": "Marca Nueve",
        "companyId": 1,
        "url": "http://phishing9.com"
    },
    {
        "id": 10,
        "name": "Phishing 10",
        "description": "",
        "isActive": True,
        "createdAt": "2024-10-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-10-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client J",
        "type": "Email",
        "brand": "Marca Diez",
        "companyId": 3,
        "url": "http://phishing10.com"
    },
    {
        "id": 11,
        "name": "Phishing 11",
        "description": "",
        "isActive": True,
        "createdAt": "2023-11-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-11-02T00:00:00Z",
        "updatedBy": "admin",
        "client": "Client K",
        "type": "Website",
        "brand": "Marca Once",
        "companyId": 2,
        "url": "http://phishing11.com"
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
    "/{companyId}/phishing",
    response_model=Page[PhishingDTO],
    summary="Listar detecciones de phishing por compañía",
    description="Devuelve registros de phishing filtrados por companyId con paginación (page, limit)."
)
def get_phishings_by_company(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in [10, 20, 50]:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [ph for ph in fake_phishings if ph["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))

@router.get("/{companyId}/phishing/{phishing_id}", response_model=PhishingDTO)
def get_phishing_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    phishing_id: int = Path(..., description="ID del phishing"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Phishing no encontrado")
    for ph in fake_phishings:
        if ph["companyId"] == companyId and ph["id"] == phishing_id:
            return ph
    raise HTTPException(status_code=404, detail="Phishing no encontrado")


# post para importar phishing desde un archivo Excel
@router.post("/{companyId}/phishing/import", summary="Importar phishing desde Excel", description="Recibe un archivo Excel (.xlsx) con filas: client, url, type, brand, name (opcional). Inserta para la compañía.")
def import_phishings(
    companyId: int = Path(..., description="ID de la compañía"),
    file: UploadFile = File(..., description="Archivo Excel (.xlsx) con la lista de phishing (client en la primera columna)."),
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
    new_ph = []
    processed = 0
    skipped_empty = 0
    skipped_duplicates = 0
    errors = []

    max_id = max((p["id"] for p in fake_phishings), default=0)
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
        brand = None
        name = None
        if len(row) > 1 and row[1] is not None:
            url = str(row[1]).strip()
        if len(row) > 2 and row[2] is not None:
            type_ = str(row[2]).strip()
        if len(row) > 3 and row[3] is not None:
            brand = str(row[3]).strip()
        if len(row) > 4 and row[4] is not None:
            name = str(row[4]).strip()

        if url:
            exists = any(p for p in fake_phishings if p["companyId"] == companyId and p.get("url", "").lower() == url.lower())
        else:
            exists = any(p for p in fake_phishings if p["companyId"] == companyId and p["client"].lower() == client.lower())
        if exists:
            skipped_duplicates += 1
            continue

        ph = {
            "id": next_id,
            "name": name or client,
            "description": None,
            "isActive": True,
            "createdAt": now_iso,
            "createdBy": str(user_id),
            "updatedAt": now_iso,
            "updatedBy": str(user_id),
            "client": client,
            "type": type_ or "",
            "brand": brand or "",
            "companyId": companyId,
            "url": url or "",
        }
        fake_phishings.append(ph)
        new_ph.append(ph)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_ph and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron registros nuevos en el archivo.")

    summary = {
        "processed": processed,
        "added": len(new_ph),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "phishings": new_ph}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [p for p in fake_phishings if p["companyId"] == companyId]
    page_obj = paginate(filtered, Params(page=params.page, size=limit))

    try:
        existing_ids = {item.id if hasattr(item, 'id') else item['id'] for item in page_obj.items}
    except Exception:
        existing_ids = {item['id'] for item in page_obj.items}

    try:
        ph_payload = [PhishingDTO(**p) for p in new_ph]
    except Exception:
        ph_payload = new_ph

    to_append = [p for p in ph_payload if (p.id if hasattr(p, 'id') else p['id']) not in existing_ids]
    if to_append:
        page_obj.items = list(page_obj.items) + to_append
        page_obj.items = page_obj.items[:limit]
        try:
            if hasattr(page_obj, 'meta') and hasattr(page_obj.meta, 'total'):
                page_obj.meta.total = getattr(page_obj.meta, 'total', 0) + len(to_append)
        except Exception:
            pass

    return page_obj