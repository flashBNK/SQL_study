import asyncio
from decimal import Decimal

from sqlalchemy import select, func

from infrastructure.database import BaseModel, engine, async_session_factory
from infrastructure.models.models import Book, Genre, Author

async def insert_data():
    async with async_session_factory() as session:
        genre = Genre(name="Антиутопия")
        author = Author(name="Евгений Замятин")

        session.add_all([genre, author])
        await session.flush()

        book = Book(
            title="Мы",
            price=Decimal("700.00"),
            amount=100,
            genre_id=genre.id,
            author_id=author.id,
        )
        session.add(book)
        await session.commit()

async def get_books():
    async with async_session_factory() as session:
        stmt = select(Book).where(Book.price > 500).order_by(Book.price.desc())

        result = await session.scalars(stmt)
        books = result.all()

        for book in books:
            print(book.title, book.price, book.amount)

async def found_books_by_genre():
    async with async_session_factory() as session:
        stmt = (
            select(Genre.name, func.count(Book.id))
            .join(Book, Book.genre_id == Genre.id)
            .group_by(Genre.name)
        )

        rows = (await session.execute(stmt)).all()

        for genre_name, count_books in rows:
            print(genre_name, count_books)