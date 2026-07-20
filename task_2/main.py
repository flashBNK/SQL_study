import asyncio
import logging
import time

from infrastructure_2.database import BaseModel, engine
from infrastructure_2.repo.orm import insert_trading_results
from logging_config import setup_logging

setup_logging("DEBUG")

logger = logging.getLogger(__name__)


async def create_tables():
    async with engine.begin() as connection:
        await connection.run_sync(BaseModel.metadata.create_all)


async def main():
    t0 = time.perf_counter()
    await create_tables()
    await insert_trading_results()
    logger.info("Все файлы с биржи спарсились за %s", time.perf_counter() - t0)


if __name__ == "__main__":
    asyncio.run(main())
