from typing import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.company import Company


def list_companies(db: Session, search: str | None = None) -> Iterable[Company]:
    stmt = select(Company)
    if search:
        stmt = stmt.where(Company.name.ilike(f"%{search}%"))
    return db.execute(stmt).scalars().all()
