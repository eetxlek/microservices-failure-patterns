# inventory-service/models.py
from pydantic import BaseModel

#modelo de evento
class OrderCreatedEvent(BaseModel):
    order_id: str
    user_id: str
    amount: float
    item_id: str

#escucha eventos y procesa inventario
    
# opcional tabla inventario para simular fallo SAGA