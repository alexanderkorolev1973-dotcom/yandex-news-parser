"""Точка входа: загрузка страницы, парсинг заголовков и сохранение в CSV.

Запуск:
    python main.py --render                     # браузер + JS (реальные данные)
    python main.py --file samples/dzen_news_snapshot.html   # из локального HTML
    python main.py                              # простой requests (без JS)
    python main.py --url https://dzen.ru/news --output data/my.csv
"""
import argparse
import sys
from pathlib import Path

from config import NEWS_URL, OUTPUT_CSV
from src.browser_fetcher import fetch_html_rendered
from src.fetcher import FetchError, fetch_html
from src.parser import parse_headlines
from src.storage import save_to_csv


def build_base_url(url: str) -> str:
    """Собрать базовый URL (схема + домен) для достройки относительных ссылок."""
    from urllib.parse import urlparse

    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Парсер заголовков Яндекс.Новостей в CSV."
    )
    parser.add_argument(
        "--url", default=NEWS_URL, help="URL страницы новостей для парсинга"
    )
    parser.add_argument(
        "--file",
        default=None,
        help="Локальный HTML-файл вместо запроса в сеть "
        "(dzen.ru рендерит новости через JavaScript)",
    )
    parser.add_argument(
        "--render",
        action="store_true",
        help="Загрузить страницу в браузере с выполнением JavaScript "
        "(нужен Playwright). Даёт реальные данные с dzen.ru",
    )
    parser.add_argument(
        "--output", default=str(OUTPUT_CSV), help="Путь к выходному CSV-файлу"
    )
    args = parser.parse_args()

    if args.file:
        source = Path(args.file)
        print(f"Читаю локальный файл: {source}")
        try:
            html = source.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"Ошибка: не удалось прочитать {source}: {exc}", file=sys.stderr)
            return 1
    elif args.render:
        print(f"Открываю в браузере (JS-рендеринг): {args.url}")
        try:
            html = fetch_html_rendered(args.url)
        except FetchError as exc:
            print(f"Ошибка: {exc}", file=sys.stderr)
            return 1
    else:
        print(f"Загружаю страницу: {args.url}")
        try:
            html = fetch_html(args.url)
        except FetchError as exc:
            print(f"Ошибка: {exc}", file=sys.stderr)
            return 1

    print("Извлекаю заголовки...")
    headlines = parse_headlines(html, base_url=build_base_url(args.url))

    if not headlines:
        print(
            "Заголовки не найдены. Возможно, изменилась вёрстка страницы "
            "или контент подгружается через JavaScript.",
            file=sys.stderr,
        )
        return 2

    output_path = Path(args.output)
    save_to_csv(headlines, output_path)
    print(f"Готово! Сохранено заголовков: {len(headlines)}")
    print(f"Файл: {output_path.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
