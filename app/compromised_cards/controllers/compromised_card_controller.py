from fastapi import APIRouter, Depends, HTTPException, status, Path, Query, UploadFile, File
from fastapi.security import OAuth2PasswordBearer
from app.compromised_cards.dtos.compromised_card_dto import CompromisedCardDTO
from app.auth.utils.auth_util import verify_token as verify_jwt
from fastapi_pagination import Page, paginate, Params
import openpyxl
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_compromised_cards = [
    {
        "id": 1,
        "name": "Compromised 1",
        "description": "Tarjeta filtrada",
        "isActive": True,
        "createdAt": "2024-01-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-01-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "code": "ABC123",
        "bin": "123456",
        "date": "2024-07-01",
        "previousDetections": 2,
        "numberMasked": "1234-****-****-3456",
        "expiration": "01/26",
        "cvvMasked": "***"
    },
    {
        "id": 2,
        "name": "Compromised 2",
        "description": "Otra tarjeta",
        "isActive": True,
        "createdAt": "2024-02-01T00:00:00Z",
        "createdBy": "admin",
        "updatedAt": "2024-02-02T00:00:00Z",
        "updatedBy": "admin",
        "companyId": 1,
        "code": "DEF456",
        "bin": "654321",
        "date": "2024-08-15",
        "previousDetections": 1,
        "numberMasked": "4321-****-****-9876",
        "expiration": "08/25",
        "cvvMasked": "***"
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
    "/{companyId}/compromised-cards",
    response_model=Page[CompromisedCardDTO],
    summary="Listar tarjetas comprometidas por compañía",
    description="Devuelve tarjetas comprometidas filtradas por companyId con paginación (page, limit)."
)
def get_compromised_cards(
    companyId: int = Path(..., description="ID de la compañía"),
    token: str = Depends(verify_token),
    limit: int = Query(20, description="Tamaño de página: 10, 20 o 50"),
    params: Params = Depends()
):
    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")
    if companyId == 0:
        return paginate([], Params(page=params.page, size=limit))
    filtered = [c for c in fake_compromised_cards if c["companyId"] == companyId]
    return paginate(filtered, Params(page=params.page, size=limit))


@router.get("/{companyId}/compromised-cards/{cardId}", response_model=CompromisedCardDTO)
def get_compromised_card_by_id(
    companyId: int = Path(..., description="ID de la compañía"),
    cardId: int = Path(..., description="ID del recurso"),
    token: str = Depends(verify_token)
):
    if companyId == 0:
        raise HTTPException(status_code=404, detail="Recurso no encontrado")
    for c in fake_compromised_cards:
        if c["companyId"] == companyId and c["id"] == cardId:
            return c
    raise HTTPException(status_code=404, detail="Recurso no encontrado")


# POST para importar compromised cards desde un archivo Excel
@router.post("/{companyId}/compromised-cards/import", summary="Importar compromised cards desde Excel", description="Recibe un archivo Excel (.xlsx) con filas: name, code, bin, date, previousDetections, numberMasked, expiration, cvvMasked, description (opcional). Inserta para la compañía.")
def import_compromised_cards(
    companyId: int = Path(..., description="ID de la compañía"),
    file: UploadFile = File(..., description="Archivo Excel (.xlsx) con la lista de compromised cards (name en la primera columna)."),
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

    max_id = max((i["id"] for i in fake_compromised_cards), default=0)
    next_id = max_id + 1
    now_iso = datetime.utcnow().isoformat() + "Z"
    header_candidates = {"name", "code", "bin", "date", "previousdetections", "numbermasked", "expiration", "cvvmasked", "description"}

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

        code = None
        bin_ = None
        date = None
        previousDetections = 0
        numberMasked = None
        expiration = None
        cvvMasked = None
        description = None

        if len(row) > 1 and row[1] is not None:
            code = str(row[1]).strip()
        if len(row) > 2 and row[2] is not None:
            bin_ = str(row[2]).strip()
        if len(row) > 3 and row[3] is not None:
            date = str(row[3]).strip()
        if len(row) > 4 and row[4] is not None:
            try:
                previousDetections = int(row[4])
            except Exception:
                previousDetections = 0
        if len(row) > 5 and row[5] is not None:
            numberMasked = str(row[5]).strip()
        if len(row) > 6 and row[6] is not None:
            expiration = str(row[6]).strip()
        if len(row) > 7 and row[7] is not None:
            cvvMasked = str(row[7]).strip()
        if len(row) > 8 and row[8] is not None:
            description = str(row[8]).strip()

        exists = False
        if code:
            exists = any(i for i in fake_compromised_cards if i["companyId"] == companyId and i.get("code", "").lower() == code.lower())
        if not exists and numberMasked:
            exists = any(i for i in fake_compromised_cards if i["companyId"] == companyId and i.get("numberMasked", "").lower() == numberMasked.lower())
        if not exists and bin_:
            exists = any(i for i in fake_compromised_cards if i["companyId"] == companyId and i.get("bin", "").lower() == bin_.lower())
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
            "code": code or "",
            "bin": bin_ or "",
            "date": date or "",
            "previousDetections": previousDetections,
            "numberMasked": numberMasked or "",
            "expiration": expiration or "",
            "cvvMasked": cvvMasked or "",
        }
        fake_compromised_cards.append(item)
        new_items.append(item)
        next_id += 1

    try:
        wb.close()
    except Exception:
        pass

    if not new_items and not debug:
        raise HTTPException(status_code=400, detail="No se encontraron registros nuevos en el archivo.")

    payload = [CompromisedCardDTO(**i) for i in new_items]
    summary = {
        "processed": processed,
        "added": len(new_items),
        "skipped_empty": skipped_empty,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }

    if debug:
        return {"summary": summary, "compromised_cards": payload}

    if limit not in (10, 20, 50):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit debe ser 10, 20 o 50")

    filtered = [i for i in fake_compromised_cards if i["companyId"] == companyId]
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
