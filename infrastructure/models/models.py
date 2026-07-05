from datetime import datetime
from decimal import Decimal

from sqlalchemy import ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.database import BaseModel


class Genre(BaseModel):
    __tablename__ = "genre"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

    books: Mapped[list["Book"]] = relationship(back_populates="genre")


class Author(BaseModel):
    __tablename__ = "author"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

    books: Mapped[list["Book"]] = relationship(back_populates="author")


class Book(BaseModel):
    __tablename__ = "book"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    price: Mapped[Decimal]
    amount: Mapped[int] = mapped_column(default=0)

    genre_id: Mapped[int] = mapped_column(ForeignKey("genre.id"))
    author_id: Mapped[int] = mapped_column(ForeignKey("author.id"))

    genre: Mapped["Genre"] = relationship(back_populates="books")
    author: Mapped["Author"] = relationship(back_populates="books")


created_on: Mapped[datetime] = mapped_column(server_default=func.now())