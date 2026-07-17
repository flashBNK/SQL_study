from datetime import datetime
from decimal import Decimal

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure_1.database import BaseModel


class Genre(BaseModel):
    __tablename__ = "genre"

    __table_args__ = (UniqueConstraint("name", name="unique_genre_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

    books: Mapped[list["Book"]] = relationship(back_populates="genre")


class Author(BaseModel):
    __tablename__ = "author"

    __table_args__ = (UniqueConstraint("name", name="unique_author_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

    books: Mapped[list["Book"]] = relationship(back_populates="author")


class Book(BaseModel):
    __tablename__ = "book"

    __table_args__ = (UniqueConstraint("title", name="unique_book_title"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(unique=True)
    price: Mapped[Decimal]
    amount: Mapped[int] = mapped_column(default=0)

    genre_id: Mapped[int] = mapped_column(ForeignKey("genre.id"), index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("author.id"), index=True)

    genre: Mapped["Genre"] = relationship(back_populates="books")
    author: Mapped["Author"] = relationship(back_populates="books")

    buy_books: Mapped[list["BuyBook"]] = relationship(back_populates="book")


class City(BaseModel):
    __tablename__ = "city"

    __table_args__ = (UniqueConstraint("name", name="unique_city_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    delivery_time: Mapped[int]

    clients: Mapped[list["Client"]] = relationship(back_populates="city")


class Client(BaseModel):
    __tablename__ = "client"

    __table_args__ = (UniqueConstraint("email", name="unique_client_email"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)

    city_id: Mapped[int] = mapped_column(ForeignKey("city.id"), index=True)

    city: Mapped["City"] = relationship(back_populates="clients")
    buys: Mapped[list["Buy"]] = relationship(back_populates="client")


class Buy(BaseModel):
    __tablename__ = "buy"

    id: Mapped[int] = mapped_column(primary_key=True)
    wishes: Mapped[str]

    client_id: Mapped[int] = mapped_column(ForeignKey("client.id"), index=True)

    client: Mapped["Client"] = relationship(back_populates="buys")

    buy_books: Mapped[list["BuyBook"]] = relationship(back_populates="buy")
    buy_steps: Mapped[list["BuyStep"]] = relationship(back_populates="buy")


class BuyBook(BaseModel):
    __tablename__ = "buy_book"

    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[int] = mapped_column(default=1)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"), index=True)
    buy_id: Mapped[int] = mapped_column(ForeignKey("buy.id"), index=True)

    buy: Mapped["Buy"] = relationship(back_populates="buy_books")
    book: Mapped["Book"] = relationship(back_populates="buy_books")


class Step(BaseModel):
    __tablename__ = "step"

    __table_args__ = (
        UniqueConstraint("processing_stage", name="unique_step_processing_stage"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    processing_stage: Mapped[str] = mapped_column(unique=True)

    buy_steps: Mapped[list["BuyStep"]] = relationship(back_populates="step")


class BuyStep(BaseModel):
    __tablename__ = "buy_step"

    id: Mapped[int] = mapped_column(primary_key=True)
    start: Mapped[datetime]
    end: Mapped[datetime | None]

    buy_id: Mapped[int] = mapped_column(ForeignKey("buy.id"), index=True)
    step_id: Mapped[int] = mapped_column(ForeignKey("step.id"), index=True)

    buy: Mapped["Buy"] = relationship(back_populates="buy_steps")
    step: Mapped["Step"] = relationship(back_populates="buy_steps")
