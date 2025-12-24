# ORM Skeleton (SQLAlchemy + Alembic-ready)

This repo includes a minimal SQLAlchemy setup ready for a future DB.

## Files

- app/core/db.py: Engine and Session (`DATABASE_URL` env, defaults to SQLite `./forxite_dev.db`).
- app/models/base.py: Declarative `Base` for ORM models.
- app/models/company.py: Example model `Company` with `id`, `name`, `domain`.
- app/repositories/company_repository.py: Example repository with `list_companies()`.

## Configure DB

Set `DATABASE_URL` when you have a real DB (Postgres, etc.). Example:

```
DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/forxite
```

Currently it uses SQLite local file for dev so you can start without a DB.

## Create Tables Temporarily

You can create tables from models in a simple script (optional):

```python
# scripts/create_tables.py
from app.core.db import engine
from app.models.base import Base
from app.models.company import Company  # ensure import so mapper is known

Base.metadata.create_all(bind=engine)
```

Run:

```bash
python scripts/create_tables.py
```

## Next Steps (Alembic)

- Install: `pip install alembic`
- Init: `alembic init alembic`
- Configure `alembic.ini` with your `DATABASE_URL`.
- Generate migration: `alembic revision --autogenerate -m "init"`
- Apply: `alembic upgrade head`

## Wiring in FastAPI

- Inject `Session` with `Depends(get_db)` from `app/core/db.py` in controllers.
- Use `select()` queries and paginate via `fastapi-pagination.ext.sqlalchemy` when DB is ready.
