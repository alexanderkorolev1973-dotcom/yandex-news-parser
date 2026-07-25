"""Браузерный fetcher: рендерит страницу с выполнением JavaScript.

В отличие от :mod:`src.fetcher` (обычный ``requests``), этот модуль запускает
настоящий браузер (Chromium через Playwright), дожидается подгрузки новостей
и только потом отдаёт готовый HTML. Это нужно, потому что dzen.ru рендерит
карточки новостей на клиенте.

Playwright — необязательная зависимость. Если он не установлен, при вызове
будет понятная подсказка, как это исправить.
"""
from config import HEADERS, REQUEST_TIMEOUT
from src.fetcher import FetchError

# Селектор, по появлению которого понимаем, что новости прогрузились.
NEWS_READY_SELECTOR = 'a[href*="/news/story/"]'


def fetch_html_rendered(
    url: str,
    wait_selector: str = NEWS_READY_SELECTOR,
    timeout: int = REQUEST_TIMEOUT,
    headless: bool = True,
) -> str:
    """Загрузить страницу в браузере с выполнением JavaScript.

    :param url: адрес страницы
    :param wait_selector: CSS-селектор, появления которого ждём (признак,
        что контент прогрузился); если None — ждём только сетевого затишья
    :param timeout: таймаут ожидания в секундах
    :param headless: запускать браузер без окна (True) или видимо (False)
    :return: отрендеренный HTML-код страницы
    :raises FetchError: если Playwright не установлен или страница не загрузилась
    """
    try:
        from playwright.sync_api import TimeoutError as PWTimeoutError
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise FetchError(
            "Для рендеринга нужен Playwright. Установите его:\n"
            "    pip install playwright\n"
            "    python -m playwright install chromium"
        ) from exc

    timeout_ms = timeout * 1000

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=headless)
            context = browser.new_context(
                user_agent=HEADERS["User-Agent"],
                locale="ru-RU",
            )
            page = context.new_page()
            page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")

            if wait_selector:
                try:
                    page.wait_for_selector(wait_selector, timeout=timeout_ms)
                except PWTimeoutError:
                    # Не критично: контент мог отрисоваться без этого селектора.
                    # Отдаём то, что есть — парсер разберётся сам.
                    pass

            html = page.content()
            browser.close()
            return html
    except Exception as exc:  # noqa: BLE001 — оборачиваем любую ошибку браузера
        if isinstance(exc, FetchError):
            raise
        raise FetchError(f"Ошибка рендеринга страницы {url}: {exc}") from exc
