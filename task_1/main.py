import asyncio
from infrastructure_1.database import BaseModel, engine
from infrastructure_1.repo.orm import (
    find_buys_by_client,
    list_books_by_genre,
    find_steps_by_buy,
)
from infrastructure_1.repo.insert_data import insert_data


async def create_tables():
    async with engine.begin() as connection:
        await connection.run_sync(BaseModel.metadata.create_all)


async def main():
    await create_tables()
    await insert_data()
    await list_books_by_genre()
    print("\n" * 2)
    try:
        await find_buys_by_client(client_name="Алексей")
    except Exception as e:
        print(e)
        print("Клиент по имени Алексей не найден")
    print("\n" * 2)
    await find_steps_by_buy(buy_id=1)


if __name__ == "__main__":
    asyncio.run(main())
