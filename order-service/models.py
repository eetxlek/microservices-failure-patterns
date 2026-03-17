from pydantic import BaseModel
from sqlalchemy import Column, String, Float
from sqlalchemy.orm import declarative_base
import uuid

# Servicoo necesita modelo de DB de pedidos (si guardas), schema de request API y evento que va a RabbitMQ
Base = declarative_base()

# -------------------
# Database Model orm
# -------------------

class OrderDB(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String)
    amount = Column(Float)
    status = Column(String) # 'CREATED', 'PAID', 'FAILED'
    # created_at = Column(DateTime, default=datetime.utcnow)

# -------------------
# API Schemas request y response
# -------------------

class CreateOrderRequest(BaseModel):
    user_id: str
    amount: float


class OrderResponse(BaseModel):
    id: str
    user_id: str
    amount: float
    status: str


# -------------------
# Event Schema para broker
# -------------------

class OrderCreatedEvent(BaseModel):
    order_id: str
    user_id: str
    amount: float