"""Настройки приложения."""
from pathlib import Path

# URL страницы Яндекс.Новостей для парсинга
NEWS_URL = "https://dzen.ru/news"

# HTTP-заголовки: имитируем обычный браузер, иначе сервер может вернуть заглушку
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ru,en;q=0.9",
}

# Таймаут запроса в секундах
REQUEST_TIMEOUT = 15

# Корневая директория проекта
BASE_DIR = Path(__file__).resolve().parent

# Куда сохранять результат
DATA_DIR = BASE_DIR / "data"
OUTPUT_CSV = DATA_DIR / "headlines.csv"
