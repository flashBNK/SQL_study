from sqlalchemy.dialects.postgresql import insert

from task_2.infrastructure_2.database import async_session_factory
from task_2.applications.parse import converting_in_scheme
from task_2.infrastructure_2.models.models import SpimexTradingResults

import logging
logger = logging.getLogger(__name__)



async def insert_trading_results():
    async with async_session_factory() as session:
        batch = []
        async for trading_result in converting_in_scheme():
            batch.append(
                {
                    "exchange_product_id": trading_result.exchange_product_id,
                    "exchange_product_name": trading_result.exchange_product_name,
                    "oil_id": trading_result.exchange_product_id[:4],
                    "delivery_basis_id": trading_result.exchange_product_id[4:7],
                    "delivery_basis_name": trading_result.delivery_basis_name,
                    "delivery_type_id": trading_result.exchange_product_id[-1],
                    "volume": trading_result.volume,
                    "count": trading_result.count,
                    "total": trading_result.total,
                    "date": trading_result.date
                }
            )

            if len(batch) >= 500:
                stmt = insert(SpimexTradingResults).values(batch)

                result = stmt.on_conflict_do_nothing(
                    constraint="unique_exchange_product_date"
                )

                await session.execute(result)
                await session.commit()
                logger.info("Батч из %s элементов отправлен в базу", len(batch))
                batch.clear()

        if batch:
            stmt = insert(SpimexTradingResults).values(batch)

            result = stmt.on_conflict_do_nothing(
                constraint="unique_exchange_product_date"
            )

            await session.execute(result)

        await session.commit()
        logger.info("Все новые данные внесены в базу")