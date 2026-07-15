import asyncio
import logging
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup
from task_2.applications.models import Bulletin

logger = logging.getLogger(__name__)


async def get_spimex_files(url):
    page = 1

    async with httpx.AsyncClient(headers={"User-Agent": "Mozilla/5.0"}) as client:
        while True:
            logger.info("Страница %s начала парситься в базу", page)
            params = {
                "page": f"page-{page}",
                "bxajaxid": "d609bce6ada86eff0b6f7e49e6bae904",
            }
            response = await client.get(url, params=params)

            soup = BeautifulSoup(response.text, features="html.parser")

            for link in soup.find_all("a", href=True):
                href = link["href"]

                if ".xls" in href:
                    res = await client.get(urljoin(url, href))
                    res.raise_for_status()
                    yield Bulletin(url=urljoin(url, href), content=res.content, type="xls")
                elif ".pdf" in href:
                    res = await client.get(urljoin(url, href))
                    res.raise_for_status()
                    yield Bulletin(url=urljoin(url, href), content=res.content, type="pdf")

            await asyncio.sleep(0.5)
            if not (".pdf" in response.text or ".xls" in response.text):
                break
            logger.info("Страница %s внесена в базу", page)
            page += 1
