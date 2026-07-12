from decimal import Decimal
from datetime import datetime

from task_1.infrastructure_1.database import async_session_factory
from task_1.infrastructure_1.models.models import Book, Genre, Author, Step, BuyBook, Buy, BuyStep, Client, City


async def insert_data():
    async with async_session_factory() as session:
        genre1 = Genre(name="Антиутопия")
        genre2 = Genre(name="фэнтези")

        author1 = Author(name="Евгений Замятин")
        author2 = Author(name="Джоан Роулинг")
        author3 = Author(name="Джордж Оруэлл")

        city1 = City(name="Москва", delivery_time=2)
        city2 = City(name="Сургут", delivery_time=5)

        step1 = Step(processing_stage="сборка")
        step2 = Step(processing_stage="доставка")
        step3 = Step(processing_stage="получение")


        session.add_all([genre1, genre2, author1, author2, author3, city1, city2, step1, step2, step3])
        await session.flush()

        book1 = Book(
            title="Мы",
            price=Decimal("700.00"),
            amount=100,
            genre_id=genre1.id,
            author_id=author1.id,
        )

        book2 = Book(
            title="1984",
            price=Decimal("800.00"),
            amount=60,
            genre_id=genre1.id,
            author_id=author3.id,
        )
        session.add_all([book1, book2])

        harry_potter_titles = ["Гарри Поттер и философский камень", "Гарри Поттер и Тайная комната", "Гарри Поттер и узник Азкабана", "Гарри Поттер и Кубок огня", "Гарри Поттер и Орден Феникса", "Гарри Поттер и Принц-полукровка", "Гарри Поттер и Дары Смерти"]
        harry_potter_books = []

        for title in harry_potter_titles:
            book = Book(
                title=title,
                price=Decimal("1000.00"),
                amount=150,
                genre_id=genre2.id,
                author_id=author2.id,
            )
            harry_potter_books.append(book)

        session.add_all([book1, book2, *harry_potter_books])
        await session.flush()

        client1 = Client(
            name="Александр",
            email="alex123@gmail.com",
            city_id=city1.id,
        )

        client2 = Client(
            name="Алексей",
            email="leha123@gmail.com",
            city_id=city1.id,
        )

        client3 = Client(
            name="Тимур",
            email="Tima123@gmail.com",
            city_id=city2.id,
        )

        session.add_all([client1, client2, client3])
        await session.flush()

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
                book_id=harry_potter_books[0].id,
                buy_id=buy_leha.id,
            ),
            BuyBook(
                amount=1,
                book_id=harry_potter_books[1].id,
                buy_id=buy_leha.id,
            ),
            BuyBook(
                amount=1,
                book_id=harry_potter_books[2].id,
                buy_id=buy_timur.id,
            ),
            BuyBook(
                amount=1,
                book_id=harry_potter_books[3].id,
                buy_id=buy_timur.id,
            ),
            BuyBook(
                amount=1,
                book_id=harry_potter_books[4].id,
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