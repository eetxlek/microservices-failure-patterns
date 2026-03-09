from sqlalchemy import Column, String
from sqlalchemy.orm import declarative_base
from pydantic import BaseModel

#DB + Pydantic para FastAPI → endpoint /items/{id}.

Base = declarative_base()


# -------------------
# Database Model
# -------------------

class ItemDB(Base):
    __tablename__ = "items"

    id = Column(String, primary_key=True)
    value = Column(String)


# -------------------
# API Schemas respuesta API
# -------------------

class ItemResponse(BaseModel):
    id: str
    value: str

    class Config:
        orm_mode = True