import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Try loading project .env if present (no noisy prints)
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
ENV_PATH = os.path.join(ROOT_DIR, ".env")
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)

# Allow empty DATABASE_URL for in-memory / dev modes
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

if DATABASE_URL:
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
        pool_pre_ping=True,
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
else:
    engine = None
    SessionLocal = None

Base = declarative_base()


def get_db() -> Generator:
    if SessionLocal is None:
        raise RuntimeError("Database not configured. Set DATABASE_URL to use SQL DB.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
