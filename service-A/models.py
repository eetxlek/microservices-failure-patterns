# service-A/models.py
from pydantic import BaseModel

class ItemRequest(BaseModel):
    id: str

class ItemResponse(BaseModel):
    id: str
    value: str

#para fallo cascada
class ErrorResponse(BaseModel):
    detail: str