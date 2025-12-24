import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app.core.db import Base, engine
from app.auth.repositories.auth_model import User

Base.metadata.create_all(bind=engine)
print("Tablas creadas exitosamente.")