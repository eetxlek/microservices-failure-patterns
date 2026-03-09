from pydantic import BaseModel

class OrderCreated(BaseModel):
    order_id: str
    user_id: str
    amount: float