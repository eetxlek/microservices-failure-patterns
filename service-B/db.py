# Conecta y obtiene el dato relacionado con el id, mediante cursor

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import ItemDB

DATABASE_URL = "postgresql://lab:lab@postgres:5432/labdb"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)


def get_data(item_id: str):

    session = SessionLocal()

    item = session.query(ItemDB).filter(ItemDB.id == item_id).first()

    if not item:
        return {"id": item_id, "value": "not found"}

    return {"id": item.id, "value": item.value}