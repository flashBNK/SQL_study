import re

import httpx
import asyncio
import pandas
import pdfplumber
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from task_2.applications.models import Bulletin, TreadingResults
from io import BytesIO
from datetime import datetime

pandas.set_option("display.max_columns", None)
pandas.set_option("display.max_colwidth", None)


URL = "https://spimex.com/markets/oil_products/trades/results/"



async def get_pdf_files(url):
    page = 1

    async with httpx.AsyncClient(headers = {"User-Agent": "Mozilla/5.0"}) as client:
        while True:
            print(f"Страница {page} начала парситься в базу")
            params = {
                "page": f"page-{page}",
                "bxajaxid": "d609bce6ada86eff0b6f7e49e6bae904"
            }
            response = await client.get(url, params=params)

            soup = BeautifulSoup(response.text, features="html.parser")

            for link in soup.find_all("a", href=True):
                href = link["href"]

                if ".xls" in href:
                    res = await client.get(urljoin(URL, href))
                    res.raise_for_status()
                    yield Bulletin(url=urljoin(URL, href), content=res.content, type="xls")
                elif ".pdf" in href:
                    res = await client.get(urljoin(URL, href))
                    res.raise_for_status()
                    yield Bulletin(url=urljoin(URL, href), content=res.content, type="pdf")

            await asyncio.sleep(0.5)
            if not (".pdf" in response.text or ".xls" in response.text):
                break
            print(f"Страница {page} внесена в базу")
            page += 1


async def converting_in_scheme():
    async for bull in get_pdf_files(URL):
        flag = False
        skip_row = []
        file = BytesIO(bull.content)
        if bull.type == "xls":
            print(f".xls файл начал парситься")
            data = pandas.read_excel(file, engine="xlrd", header=None)
            date = data.iat[3, 1][-10:]
            if int(date[-4:]) < 2023:
                print(f"файл слишком старый ({date})")
                break
            for i, row in data.iterrows():
                row = row.to_dict()
                if row[1] == "Итого:" and flag:
                    flag = False
                elif flag and i not in skip_row:
                    if row[14] != "-" and isinstance(row[2], str):
                        try:
                            result = TreadingResults(
                                exchange_product_id=row[1],
                                exchange_product_name=row[2],
                                delivery_basis_name=row[3],
                                volume=row[4], total=row[5],
                                count=row[14],
                                date=datetime.strptime(date, "%d.%m.%Y"))

                            yield result
                        except Exception:
                            print("Файл:", bull.url)
                            print("Дата:", date)
                            print("Строка:", i)
                            print(row)
                            print(type(row[2]))


                if row[1] == "Единица измерения: Метрическая тонна":
                    flag = True
                    skip_row.append(int(i) + 1)
                    skip_row.append(int(i) + 2)

        else:
            print(f".pdf файл начал парситься")
            with pdfplumber.open(BytesIO(bull.content)) as pdf:
                date_re = re.compile(r"\d{2}\.\d{2}\.\d{4}")
                words = pdf.pages[0].extract_words()

                date = None

                for i, word in enumerate(words):
                    if date_re.fullmatch(word["text"]):
                        print(word["text"])
                        date = word["text"]
                        date = datetime.strptime(date, "%d.%m.%Y")
                        break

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
                                    result = TreadingResults(
                                        exchange_product_id=clean(row[0]),
                                        exchange_product_name=clean(row[1]),
                                        delivery_basis_name=clean(row[2]),
                                        volume=int(row[3]),
                                        total=int(float(row[4])),
                                        count=int(row[13]),
                                        date=date
                                    )

                                    yield result

                                except Exception as e:
                                    print("Файл:", bull.url)
                                    print("Дата:", date)
                                    print(row)
                                    print(e)
                                    break
        print(f" файл проверен")



def clean(value):
    if isinstance(value, str):
        return " ".join(value.split())
    return value
