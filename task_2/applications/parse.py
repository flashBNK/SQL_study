import logging
import re
from datetime import datetime
from decimal import Decimal
from io import BytesIO

import pandas
import pdfplumber

from applications.downloader import get_spimex_files
from applications.models import TradingResults

logger = logging.getLogger(__name__)

pandas.set_option("display.max_columns", None)
pandas.set_option("display.max_colwidth", None)


URL = "https://spimex.com/markets/oil_products/trades/results/"


async def converting_in_scheme():
    async for bull in get_spimex_files(URL):
        flag = False
        skip_row = []
        file = BytesIO(bull.content)
        if bull.type == "xls":
            logger.debug(".xls файл начал парситься")
            data = pandas.read_excel(file, engine="xlrd", header=None)
            date = data.iat[3, 1][-10:]
            if int(date[-4:]) < 2023:
                logger.error("Файл слишком старый %s", date)
                break
            for i, row in data.iterrows():
                row = row.to_dict()
                if row[1] == "Итого:" and flag:
                    flag = False
                elif flag and i not in skip_row:
                    if row[14] != "-" and isinstance(row[2], str):
                        try:
                            result = TradingResults(
                                exchange_product_id=row[1],
                                exchange_product_name=row[2],
                                delivery_basis_name=row[3],
                                volume=row[4],
                                total=row[5],
                                count=row[14],
                                date=datetime.strptime(date, "%d.%m.%Y"),
                            )

                            yield result
                        except Exception as e:
                            logger.error(
                                "Файл: %s \nДата: %s \nСтрока: %s \nОшибка: %s",
                                bull.url,
                                date,
                                row,
                                e,
                            )
                            continue

                if row[1] == "Единица измерения: Метрическая тонна":
                    flag = True
                    skip_row.append(int(i) + 1)
                    skip_row.append(int(i) + 2)

        else:
            logger.debug(".pdf файл начал парситься")
            with pdfplumber.open(BytesIO(bull.content)) as pdf:
                date_re = re.compile(r"\d{2}\.\d{2}\.\d{4}")
                words = pdf.pages[0].extract_words()

                date = None

                for _, word in enumerate(words):
                    if date_re.fullmatch(word["text"]):
                        date = word["text"]
                        date = datetime.strptime(date, "%d.%m.%Y")
                        break

                if date < datetime.strptime("30.12.2023", "%d.%m.%Y"):
                    logger.error("Файл слишком старый %s", date)

                for page_num, page in enumerate(pdf.pages):
                    if page_num == 0:
                        metric_top = None

                        words = page.extract_words()

                        for i in range(len(words) - 2):
                            if words[i]["text"] == "Метрическая" and words[i + 1]["text"] == "тонна":
                                metric_top = words[i]["top"]
                                break

                        if metric_top is None:
                            continue

                        page = page.crop((0, metric_top, page.width, page.height))

                    tables = page.extract_tables(
                        table_settings={
                            "vertical_strategy": "lines",
                            "horizontal_strategy": "lines",
                        }
                    )

                    for table in tables:
                        if not table:
                            continue

                        for row in table:
                            if row is None:
                                continue

                            code = row[0]

                            if not isinstance(code, str):
                                continue

                            if code.startswith("Код"):
                                continue

                            if row[13] != "-" and isinstance(row[1], str):
                                try:
                                    result = TradingResults(
                                        exchange_product_id=clean(row[0]),
                                        exchange_product_name=clean(row[1]),
                                        delivery_basis_name=clean(row[2]),
                                        volume=Decimal(str(row[3]).replace(" ", "")),
                                        total=Decimal(str(row[4]).replace(" ", "")),
                                        count=int(str(row[13]).replace(" ", "")),
                                        date=date,
                                    )

                                    yield result

                                except Exception as e:
                                    logger.error(
                                        "Файл: %s \nДата: %s \nСтрока: %s \nОшибка: %s",
                                        bull.url,
                                        date,
                                        row,
                                        e,
                                    )
                                    continue
        logger.debug("Файл проверен")


def clean(value):
    if isinstance(value, str):
        return " ".join(value.split())
    return value
