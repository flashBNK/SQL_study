import asyncio
import logging
import time
from urllib.parse import urljoin

import aiohttp
from aiohttp import ClientResponseError
from bs4 import BeautifulSoup

from applications.models import Bulletin

logger = logging.getLogger(__name__)


async def get_spimex_files(url):
    page = 1
    sem = asyncio.Semaphore(3)

    async with aiohttp.ClientSession(
        headers={"User-Agent": "Mozilla/5.0"}
    ) as session:  # aiohttp дала прирост к скорости на 4%
        while True:
            logger.info("Страница %s начала парситься в базу", page)
            t0 = time.perf_counter()
            params = {
                "page": f"page-{page}",
                "bxajaxid": "d609bce6ada86eff0b6f7e49e6bae904",
            }

            text = await fetch_page(session, url, params)
            if text is None:
                logger.error("Страница %s не загрузилась после повторов — парсинг остановлен", page)
                break

            soup = BeautifulSoup(text, features="html.parser")

            tasks = []
            for link in soup.find_all("a", href=True):
                href = link["href"]
                if not (".xls" in href or ".pdf" in href):
                    continue

                tasks.append(download_bulletins(session, href, url, sem))

            # bulletins = await asyncio.gather(*tasks) # ускорение чтения всех 10 файлов с одной страницы: с 3 до 1.5 сек
            # for bulletin in bulletins:
            #     yield bulletin

            for task in asyncio.as_completed(tasks):  # работает на 2% быстрее, чем gather()
                bulletin = await task
                if bulletin:
                    yield bulletin

            if not (".pdf" in text or ".xls" in text):
                break
            logger.info("Страница %s внесена в базу", page)
            page += 1
            logger.info("Все файлы страницы спарсились за %s", time.perf_counter() - t0)


async def download_bulletins(client, href, url, sem):
    if ".xls" in href:
        bulletin_type = "xls"
    elif ".pdf" in href:
        bulletin_type = "pdf"
    else:
        return None
    full_url = urljoin(url, href)
    async with sem:
        for attempt in range(1, 6):
            time0 = time.perf_counter()
            try:
                async with client.get(full_url) as res:
                    res.raise_for_status()
                    content = await res.read()
                    logger.info("Один файл спарсился со страницы за %s", time.perf_counter() - time0)
                    return Bulletin(url=full_url, content=content, type=bulletin_type)
            except ClientResponseError as e:
                if e.status not in (429, 500, 502, 503, 504) or attempt == 5:
                    logger.error("Не удалось скачать %s (попытка %s/5): %s", full_url, attempt, e)
                    return None
                delay = attempt**2
                logger.warning(
                    "Ошибка %s при загрузке %s (попытка %s/5), повтор через %.1f сек",
                    e.status,
                    full_url,
                    attempt,
                    delay,
                )
                await asyncio.sleep(delay)
        return None


async def fetch_page(session, url, params):
    for attempt in range(1, 6):
        try:
            async with session.get(url, params=params) as response:
                response.raise_for_status()
                return await response.text()
        except ClientResponseError as e:
            if e.status not in (429, 500, 502, 503, 504) or attempt == 5:
                logger.error("Страница не загрузилась (попытка %s/5): %s", attempt, e)
                return None
            delay = attempt**2
            logger.warning("Страница вернула %s, повтор через %.1f сек (попытка %s/5)", e.status, delay, attempt)
            await asyncio.sleep(delay)
    return None
