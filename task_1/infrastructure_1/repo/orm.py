from sqlalchemy import select

from task_1.infrastructure_1.database import async_session_factory
from task_1.infrastructure_1.models.models import Book, Genre, Author, Step, BuyBook, Buy, BuyStep, Client


async def find_buys_by_client(client_name: str):
    async with async_session_factory() as session:
        stmt = (
            select(Client).where(Client.name == client_name)
        )
        result = await session.execute(stmt)
        client = result.scalar_one_or_none()

        stmt = (
            select(Buy.wishes, Book.title)
            .select_from(Buy)
            .where(Buy.client_id == client.id)
            .join(BuyBook, BuyBook.buy_id == Buy.id)
            .join(Book, Book.id == BuyBook.book_id)
        )

        rows = (await session.execute(stmt)).all()

        for buy_wishes, book_title in rows:
            print(f"{client_name} | {buy_wishes} | {book_title}")


async def list_books_by_genre():
    async with async_session_factory() as session:
        stmt = (
            select(Genre.name, Book.title, Author.name)
            .join(Book, Book.genre_id == Genre.id)
            .join(Author, Author.id == Book.author_id)
        )

        rows = (await session.execute(stmt)).all()

        for genre_name, book_title, author_name in rows:
            print(f'{genre_name}: "{book_title}" {author_name}')


async def find_steps_by_buy(buy_id: int):
    async with async_session_factory() as session:
        stmt = (
            select(Client.name, Step.processing_stage, BuyStep.start, BuyStep.end)
            .select_from(Buy)
            .where(Buy.id == buy_id)
            .join(Buy.client)
            .join(Buy.buy_steps)
            .join(BuyStep.step)
        )

        rows = (await session.execute(stmt)).all()

        for client_name, processing_stage, start, end in rows:
            print(f"{client_name} | {processing_stage}: {start.strftime('%Y-%m-%d %H:%M')} - {end.strftime('%Y-%m-%d %H:%M')}")