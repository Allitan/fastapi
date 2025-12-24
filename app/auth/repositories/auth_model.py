from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.core.db import Base

class User(Base):
    __tablename__ = "auth"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    refresh_token = Column(String)
    refresh_token_expiry = Column(DateTime)
    failed_attempts = Column(Integer, default=0)
    is_locked = Column(Boolean, default=False)
    unlock_requested = Column(Boolean, default=False)
    reset_token = Column(String)
    reset_token_expiry = Column(DateTime)
    created_at = Column(DateTime)
    last_login_in = Column(DateTime)