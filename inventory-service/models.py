# inventory-service/models.py
from unittest.mock import Base
from pydantic import BaseModel
from sqlalchemy import Column, String


# -------------------
# Database Model
# -------------------

class ItemDB(Base):
    __tablename__ = "items"

    id = Column(String, primary_key=True)
    value = Column(String)


#modelo de evento
class OrderCreatedEvent(BaseModel):
    order_id: str
    user_id: str
    amount: float
    item_id: str

#escucha eventos y procesa inventario
    
# opcional tabla inventario para simular fallo SAGA