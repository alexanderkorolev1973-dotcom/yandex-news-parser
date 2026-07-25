"""Получение HTML-страницы новостей."""
import requests

from config import HEADERS, REQUEST_TIMEOUT


class FetchError(Exception):
    """Ошибка при загрузке страницы."""


def fetch_html(url: str) -> str:
    """Загрузить HTML-страницу по указанному URL.

    :param url: адрес страницы
    :return: HTML-код страницы в виде строки
    :raises FetchError: при сетевой ошибке или плохом HTTP-статусе
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise FetchError(f"Не удалось загрузить страницу {url}: {exc}") from exc

    # requests не всегда правильно определяет кодировку — доверяем apparent_encoding
    response.encoding = response.apparent_encoding
    return response.text
