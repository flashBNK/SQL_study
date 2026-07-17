from decimal import Decimal
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from infrastructure_1.database import async_session_factory
from infrastructure_1.models.models import (
    Book,
    Genre,
    Author,
    Step,
    BuyBook,
    Buy,
    BuyStep,
    Client,
    City,
)


async def insert_data():
    async with async_session_factory() as session:
        stmt = insert(Genre).values([{"name": "Антиутопия"}, {"name": "Фэнтези"}])
        result = stmt.on_conflict_do_nothing(constraint="unique_genre_name")
        await session.execute(result)

        dystopia = await session.scalar(select(Genre).where(Genre.name == "Антиутопия"))
        fantasy = await session.scalar(select(Genre).where(Genre.name == "Фэнтези"))

        stmt = insert(Author).values(
            [
                {"name": "Евгений Замятин"},
                {"name": "Джоан Роулинг"},
                {"name": "Джордж Оруэлл"},
            ]
        )
        result = stmt.on_conflict_do_nothing(constraint="unique_author_name")
        await session.execute(result)

        author1 = await session.scalar(
            select(Author).where(Author.name == "Евгений Замятин")
        )
        author2 = await session.scalar(
            select(Author).where(Author.name == "Джоан Роулинг")
        )
        author3 = await session.scalar(
            select(Author).where(Author.name == "Джордж Оруэлл")
        )

        stmt = insert(City).values(
            [
                {"name": "Москва", "delivery_time": 2},
                {"name": "Сургут", "delivery_time": 5},
            ]
        )
        result = stmt.on_conflict_do_nothing(constraint="unique_city_name")
        await session.execute(result)

        city1 = await session.scalar(select(City).where(City.name == "Москва"))
        city2 = await session.scalar(select(City).where(City.name == "Сургут"))

        stmt = insert(Step).values(
            [
                {"processing_stage": "сборка"},
                {"processing_stage": "доставка"},
                {"processing_stage": "получение"},
            ]
        )
        result = stmt.on_conflict_do_nothing(constraint="unique_step_processing_stage")
        await session.execute(result)

        step1 = await session.scalar(
            select(Step).where(Step.processing_stage == "сборка")
        )
        step2 = await session.scalar(
            select(Step).where(Step.processing_stage == "доставка")
        )
        step3 = await session.scalar(
            select(Step).where(Step.processing_stage == "получение")
        )

        book1 = Book(
            title="Мы",
            price=Decimal("700.00"),
            amount=100,
            genre_id=dystopia.id,
            author_id=author1.id,
        )

        book2 = Book(
            title="1984",
            price=Decimal("800.00"),
            amount=60,
            genre_id=dystopia.id,
            author_id=author3.id,
        )

        stmt = insert(Book).values(
            [
                {
                    "title": "Мы",
                    "price": Decimal("700.00"),
                    "amount": 100,
                    "genre_id": dystopia.id,
                    "author_id": author1.id,
                },
                {
                    "title": "1984",
                    "price": Decimal("800.00"),
                    "amount": 60,
                    "genre_id": dystopia.id,
                    "author_id": author3.id,
                },
            ]
        )
        result = stmt.on_conflict_do_nothing(constraint="unique_book_title")
        await session.execute(result)

        book1 = await session.scalar(select(Book).where(Book.title == "Мы"))

        book2 = await session.scalar(select(Book).where(Book.title == "1984"))

        harry_potter_titles = [
            "Гарри Поттер и философский камень",
            "Гарри Поттер и Тайная комната",
            "Гарри Поттер и узник Азкабана",
            "Гарри Поттер и Кубок огня",
            "Гарри Поттер и Орден Феникса",
            "Гарри Поттер и Принц-полукровка",
            "Гарри Поттер и Дары Смерти",
        ]
        harry_potter_books = []

        for title in harry_potter_titles:
            book = {
                "title": title,
                "price": Decimal("1000.00"),
                "amount": 150,
                "genre_id": fantasy.id,
                "author_id": author2.id,
            }
            harry_potter_books.append(book)

        stmt = insert(Book).values(harry_potter_books)
        result = stmt.on_conflict_do_nothing(constraint="unique_book_title")
        await session.execute(result)

        harry_potter_book_1 = await session.scalar(
            select(Book).where(Book.title == "Гарри Поттер и философский камень")
        )

        harry_potter_book_2 = await session.scalar(
            select(Book).where(Book.title == "Гарри Поттер и Тайная комната")
        )

        harry_potter_book_3 = await session.scalar(
            select(Book).where(Book.title == "Гарри Поттер и узник Азкабана")
        )

        harry_potter_book_4 = await session.scalar(
            select(Book).where(Book.title == "Гарри Поттер и Кубок огня")
        )

        harry_potter_book_5 = await session.scalar(
            select(Book).where(Book.title == "Гарри Поттер и Орден Феникса")
        )

        stmt = insert(Client).values(
            [
                {
                    "name": "Александр",
                    "email": "alex123@gmail.com",
                    "city_id": city1.id,
                },
                {"name": "Алексей", "email": "leha123@gmail.com", "city_id": city1.id},
                {"name": "Тимур", "email": "Tima123@gmail.com", "city_id": city2.id},
            ]
        )
        result = stmt.on_conflict_do_nothing(constraint="unique_client_email")
        await session.execute(result)

        client1 = await session.scalar(
            select(Client).where(Client.email == "alex123@gmail.com")
        )

        client2 = await session.scalar(
            select(Client).where(Client.email == "leha123@gmail.com")
        )

        client3 = await session.scalar(
            select(Client).where(Client.email == "Tima123@gmail.com")
        )

        buy_alex = Buy(
            wishes="Доставка до двери",
            client_id=client1.id,
        )

        buy_leha = Buy(
            wishes="Позвонить за час до доставки",
            client_id=client2.id,
        )

        buy_timur = Buy(
            wishes="Упаковать книги в подарочную бумагу",
            client_id=client3.id,
        )

        session.add_all([buy_alex, buy_leha, buy_timur])
        await session.flush()

        buy_books = [
            BuyBook(
                amount=1,
                book_id=book1.id,
                buy_id=buy_alex.id,
            ),
            BuyBook(
                amount=1,
                book_id=book2.id,
                buy_id=buy_alex.id,
            ),
            BuyBook(
                amount=2,
                book_id=harry_potter_book_1.id,
                buy_id=buy_leha.id,
            ),
            BuyBook(
                amount=1,
                book_id=harry_potter_book_2.id,
                buy_id=buy_leha.id,
            ),
            BuyBook(
                amount=1,
                book_id=harry_potter_book_3.id,
                buy_id=buy_timur.id,
            ),
            BuyBook(
                amount=1,
                book_id=harry_potter_book_4.id,
                buy_id=buy_timur.id,
            ),
            BuyBook(
                amount=1,
                book_id=harry_potter_book_5.id,
                buy_id=buy_timur.id,
            ),
        ]

        session.add_all(buy_books)

        buy_steps = [
            BuyStep(
                start=datetime(2026, 6, 15, 10, 0),
                end=datetime(2026, 6, 15, 12, 0),
                buy_id=buy_alex.id,
                step_id=step1.id,
            ),
            BuyStep(
                start=datetime(2026, 6, 15, 12, 30),
                end=datetime(2026, 6, 17, 15, 0),
                buy_id=buy_alex.id,
                step_id=step2.id,
            ),
            BuyStep(
                start=datetime(2026, 6, 17, 15, 30),
                end=datetime(2026, 6, 20, 16, 0),
                buy_id=buy_alex.id,
                step_id=step3.id,
            ),
            BuyStep(
                start=datetime(2026, 6, 4, 11, 0),
                end=datetime(2026, 6, 4, 13, 0),
                buy_id=buy_leha.id,
                step_id=step1.id,
            ),
            BuyStep(
                start=datetime(2026, 6, 4, 13, 30),
                end=None,
                buy_id=buy_leha.id,
                step_id=step2.id,
            ),
            BuyStep(
                start=datetime(2026, 7, 5, 14, 0),
                end=None,
                buy_id=buy_timur.id,
                step_id=step1.id,
            ),
        ]

        session.add_all(buy_steps)

        await session.commit()
