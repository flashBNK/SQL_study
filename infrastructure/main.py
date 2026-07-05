import asyncio
from infrastructure.database import BaseModel, engine, async_session_factory
from infrastructure.repo.orm import insert_data, get_books, found_books_by_genre


async def create_tables():
    async with engine.begin() as connection:
        await connection.run_sync(BaseModel.metadata.create_all)

async def main():
    await create_tables()
    # await insert_data()
    await get_books()
    await found_books_by_genre()

if __name__ == "__main__":
    asyncio.run(main())