from pydantic import BaseModel
from datetime import datetime


class TreadingResults(BaseModel):
    exchange_product_id: str
    exchange_product_name: str
    delivery_basis_name: str
    volume: int | None
    total: int | None
    count: int | None
    date: datetime


class Bulletin(BaseModel):
    url: str
    content: bytes
    type: str