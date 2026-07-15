import asyncio

from task_2.infrastructure_2.database import BaseModel, engine
from task_2.infrastructure_2.repo.orm import insert_trading_results

from logging_config import setup_logging

setup_logging("DEBUG")


async def create_tables():
    async with engine.begin() as connection:
        await connection.run_sync(BaseModel.metadata.create_all)


async def main():
    await create_tables()
    await insert_trading_results()


if __name__ == "__main__":
    asyncio.run(main())
