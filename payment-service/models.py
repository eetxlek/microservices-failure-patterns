# payment-service/models.py

from pydantic import BaseModel

class OrderCreatedEvent(BaseModel):
    order_id: str
    user_id: str
    amount: float  

#Escucha eventos y procesa pagos. 
