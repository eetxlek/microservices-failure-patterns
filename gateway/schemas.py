# gateway/schemas.py
from pydantic import BaseModel

class RequestA(BaseModel):
    item_id: str

class ResponseA(BaseModel):
    id: str
    value: str