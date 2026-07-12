from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, UniqueConstraint, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from task_2.infrastructure_2.database import BaseModel


class SpimexTradingResults(BaseModel):
    __tablename__ = "spimex_trading_results"

    __table_args__ = (
        UniqueConstraint('exchange_product_id', 'date', name="unique_exchange_product_date"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    exchange_product_id: Mapped[str]
    exchange_product_name: Mapped[str]
    oil_id: Mapped[str]
    delivery_basis_id: Mapped[str]
    delivery_basis_name: Mapped[str]
    delivery_type_id: Mapped[str]
    volume: Mapped[int]
    total: Mapped[BigInteger] = mapped_column(BigInteger)
    count: Mapped[int]
    date: Mapped[datetime]
    created_on: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_on: Mapped[datetime | None] = mapped_column(onupdate=func.now(), nullable=True)
