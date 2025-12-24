from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    # Placeholder mixin if you later add created_at/updated_at
    pass
