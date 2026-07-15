from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class TradingResults(BaseModel):
    exchange_product_id: str
    exchange_product_name: str
    delivery_basis_name: str
    volume: Decimal | None
    total: Decimal | None
    count: Decimal | None
    date: datetime


class Bulletin(BaseModel):
    url: str
    content: bytes
    type: str
