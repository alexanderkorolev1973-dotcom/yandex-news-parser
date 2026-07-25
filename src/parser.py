"""Извлечение заголовков новостей из HTML.

Селекторы основаны на реальной разметке dzen.ru/news (бывшие Яндекс.Новости),
снятой с живой страницы. Заголовки лежат в ссылках на сюжеты вида
``/news/story/<id>``. У карточек есть классы с хешированными суффиксами,
например ``news-site--card-news__titleLink-2Q`` — суффикс меняется между
сборками сайта, поэтому мы цепляемся за устойчивую часть класса и за URL.
"""
from dataclasses import dataclass

from bs4 import BeautifulSoup


@dataclass
class Headline:
    """Одна новость: заголовок и ссылка на источник."""

    title: str
    link: str


# Устойчивые CSS-селекторы, найденные при обзоре живой страницы.
# Порядок — от специфичных к общим; дубликаты отсекаются ниже.
SELECTORS = [
    'a[class*="titleLink"]',       # крупные карточки с заголовком
    'a[class*="rootElement"]',     # компактные карточки топа
    'a[href*="/news/story/"]',     # запасной вариант: любая ссылка на сюжет
]

# Минимальная длина осмысленного заголовка
MIN_TITLE_LEN = 15


def parse_headlines(html: str, base_url: str = "") -> list[Headline]:
    """Извлечь заголовки новостей из HTML-кода страницы.

    :param html: HTML-код страницы
    :param base_url: базовый URL для достройки относительных ссылок
    :return: список найденных заголовков без дубликатов, в порядке появления
    """
    soup = BeautifulSoup(html, "lxml")
    headlines: list[Headline] = []
    seen: set[str] = set()

    for selector in SELECTORS:
        for tag in soup.select(selector):
            title = tag.get_text(strip=True)
            if len(title) < MIN_TITLE_LEN:
                continue

            link = tag.get("href", "")
            if link.startswith("/") and base_url:
                link = base_url.rstrip("/") + link

            key = title.lower()
            if key in seen:
                continue
            seen.add(key)
            headlines.append(Headline(title=title, link=link))

    return headlines
