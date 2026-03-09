# payment-service/models.py

from pydantic import BaseModel

class OrderCreatedEvent(BaseModel):
    order_id: str
    user_id: str
    amount: float  

#solo escucha eventos y procesa pagos. 
# Necesita el modelo de evento que consume. 
# Puede tener modelo DB propio para registrar pagos procesados.