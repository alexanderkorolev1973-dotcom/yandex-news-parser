"""Сохранение заголовков в CSV-файл."""
import csv
from datetime import datetime
from pathlib import Path

from src.parser import Headline


def save_to_csv(headlines: list[Headline], output_path: Path) -> None:
    """Сохранить список заголовков в CSV-файл.

    Файл создаётся с колонками: номер, заголовок, ссылка, дата сбора.
    Кодировка utf-8-sig — чтобы кириллица корректно открывалась в Excel.

    :param headlines: список заголовков для записи
    :param output_path: путь к CSV-файлу
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["№", "Заголовок", "Ссылка", "Дата сбора"])
        for index, headline in enumerate(headlines, start=1):
            writer.writerow([index, headline.title, headline.link, collected_at])
