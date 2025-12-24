from fastapi import APIRouter, Depends, HTTPException, status, Path, Query, UploadFile, File
from fastapi.security import OAuth2PasswordBearer
from typing import List, Optional, Literal
from app.cards.dtos.card_dto import CardDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params
import openpyxl
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_cards = [
    {
        "id": 1,
        "name": "Tarjeta Uno",
        "description": "Descripción de la Tarjeta Uno",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "carNumber": "1234-5678-9012-3456",
        "expiratiomDate": "2026-01-01",
        "cardType": "VISA"
    },
    {
        "id": 2,
        "name": "Tarjeta Dos",
        "description": "Descripción de la Tarjeta Dos",
        "isActive": False,
        "createdAt": "2023-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-02-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 6,
        "carNumber": "6543-2109-8765-4321",
        "expiratiomDate": "2025-12-31",
        "cardType": "MasterCard"
    },
    {
        "id": 3,
        "name": "Tarjeta Tres",
        "description": "Descripción de la Tarjeta Tres",
        "isActive": True,
        "createdAt": "2024-03-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-03-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "carNumber": "1111-2222-3333-4444",
        "expiratiomDate": "2027-06-30",
        "cardType": "AMEX"
    },
    {
        "id": 4,
        "name": "Tarjeta Cuatro",
        "description": "Descripción de la Tarjeta Cuatro",
        "isActive": True,
        "createdAt": "2024-04-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-04-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 6,
        "carNumber": "5555-6666-7777-8888",
        "expiratiomDate": "2026-11-15",
        "cardType": "Discover"
    },
    {
        "id": 5,
        "name": "Tarjeta Cinco",
        "description": "Descripción de la Tarjeta Cinco",
        "isActive": False,
        "createdAt": "2023-05-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-05-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 3,
        "carNumber": "9999-0000-1111-2222",
        "expiratiomDate": "2024-09-09",
        "cardType": "VISA"
    },
    {
        "id": 6,
        "name": "Tarjeta Seis",
        "description": "Descripción de la Tarjeta Seis",
        "isActive": True,
        "createdAt": "2024-06-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-06-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "carNumber": "3333-4444-5555-6666",
        "expiratiomDate": "2028-03-20",
        "cardType": "MasterCard"
    },
    {
        "id": 7,
        "name": "Tarjeta Siete",
        "description": "Descripción de la Tarjeta Siete",
        "isActive": True,
        "createdAt": "2024-07-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-07-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "carNumber": "7777-8888-9999-0000",
        "expiratiomDate": "2025-05-05",
        "cardType": "AMEX"
    },
    {
        "id": 8,
        "name": "Tarjeta Ocho",
        "description": "Descripción de la Tarjeta Ocho",
        "isActive": False,
        "createdAt": "2023-08-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-08-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 2,
        "carNumber": "2222-3333-4444-5555",
        "expiratiomDate": "2024-12-12",
        "cardType": "Discover"
    },
    {
        "id": 9,
        "name": "Tarjeta Nueve",
        "description": "Descripción de la Tarjeta Nueve",
        "isActive": True,
        "createdAt": "2024-09-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-09-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 3,
        "carNumber": "6666-7777-8888-9999",
        "expiratiomDate": "2027-08-08",
        "cardType": "VISA"
    },
    {
        "id": 10,
        "name": "Tarjeta Diez",
        "description": "Descripción de la Tarjeta Diez",
        "isActive": False,
        "createdAt": "2023-10-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2023-10-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "carNumber": "0000-1111-2222-3333",
        "expiratiomDate": "2026-04-04",
        "cardType": "MasterCard"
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
    "/{companyId}/cards",
    response_model=Page[CardDTO],
    summary="Listar tarjetas por compañía",
    description="Devuelve tarjetas filtradas por companyId con soporte de búsqueda opcional y paginación (page, limit)."
)
def get_cards_by_company(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página permitido: 10, 20 o 50"),
    params: Params = Depends(),
    search: Optional[str] = Query(None, description="Filtro por nombre o descripción")
):
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    # Filtrar por compañía
    filtered = [card for card in fake_cards if card["companyId"] == companyId]
    # Filtro opcional por búsqueda (nombre/descripcion)
    if search:
        q = search.lower()
        filtered = [c for c in filtered if q in c["name"].lower() or q in (c.get("description") or "").lower()]
    # Paginación con fastapi-pagination
    return paginate(filtered, Params(page=params.page, size=limit))

@router.get("/{companyId}/cards/{cardId}", response_model=CardDTO)
def get_card_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    cardId: int = Path(..., description="ID de la tarjeta"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Tarjeta no encontrada")
    for card in fake_cards:
        if card["companyId"] == companyId and card["id"] == cardId:
            return card
    raise HTTPException(status_code=404, detail="Tarjeta no encontrada")


# Post para importar tarjetas desde un archivo Excel
@router.post("/{companyId}/cards/import", summary="Importar tarjetas desde Excel", description="Recibe un archivo Excel (.xlsx) con filas: name, carNumber, expiratiomDate, cardType, description (opcional). Inserta las tarjetas para la compañía especificada.")
def import_cards(
    companyId: int = Path(..., description="ID de la compañía"),
    file: UploadFile = File(..., description="Archivo Excel (.xlsx) con la lista de tarjetas (name en la primera columna)."),
    token: dict = Depends(verify_token),
    debug: bool = Query(False, description="Si true, devuelve resumen (procesadas/omitidas) junto con las tarjetas"),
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
    new_cards = []
    processed = 0
    skipped_empty = 0
    skipped_duplicates = 0
    errors = []

    max_id = max((c["id"] for c in fake_cards), default=0)
    next_id = max_id + 1
    now_iso = datetime.utcnow().isoformat() + "Z"
    header_candidates = {"name", "nombre", "carnumber", "carNumber", "cardnumber", "expiratiomdate", "expiration", "cardtype", "description", "descripcion"}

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

        carNumber = None
        expiratiomDate = None
        cardType = None
        description = None
        if len(row) > 1 and row[1] is not None:
            carNumber = str(row[1]).strip()
        if len(row) > 2 and row[2] is not None:
            expiratiomDate = str(row[2]).strip()
        if len(row) > 3 and row[3] is not None:
            cardType = str(row[3]).strip()
        if len(row) > 4 and row[4] is not None:
            description = str(row[4]).strip()

        if carNumber:
            exists = any(c for c in fake_cards if c["companyId"] == companyId and c.get("carNumber", "").lower() == carNumber.lower())
        else:
            exists = any(c for c in fake_cards if c["companyId"] == companyId and c["name"].lower() == name.lower())
        if exists:
            skipped_duplicates += 1
            continue

        card = {
            "id": next_id,
            "name": name,
            "description": description or None,
            "isActive": True,
            "createdAt": now_iso,
            "createdBy": str(user_id),
            "updatedAt": now_iso,
            "updatedBy": str(user_id),
            "companyId": companyId,
            "carNumber": carNumber or "",
            "expiratiomDate": expiratiomDate or "",
            "cardType": cardType or "",
        }
        fake_cards.append(card)
        new_cards.append(card)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_cards and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron tarjetas nuevas en el archivo.")

    cards_payload = [CardDTO(**c) for c in new_cards]
    summary = {
        "processed": processed,
        "added": len(new_cards),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "cards": cards_payload}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [c for c in fake_cards if c["companyId"] == companyId]
    page_obj = paginate(filtered, Params(page=params.page, size=limit))

    try:
        existing_ids = {item.id if hasattr(item, 'id') else item['id'] for item in page_obj.items}
    except Exception:
        existing_ids = {item['id'] for item in page_obj.items}

    to_append = [c for c in cards_payload if c.id not in existing_ids]
    if to_append:
        page_obj.items = list(page_obj.items) + to_append
        page_obj.items = page_obj.items[:limit]
        try:
            if hasattr(page_obj, 'meta') and hasattr(page_obj.meta, 'total'):
                page_obj.meta.total = getattr(page_obj.meta, 'total', 0) + len(to_append)
        except Exception:
            pass

    return page_obj