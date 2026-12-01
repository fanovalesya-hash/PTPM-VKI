"""Модуль веб-парсинга.

Класс ForumParser извлекает посты с HTML-страницы и сохраняет их в БД.
По умолчанию адаптирован под https://quotes.toscrape.com/ (учебная песочница),
но легко переиспользуется под другие форумы заменой CSS-селекторов.
"""

import re
import sqlite3
from typing import Optional

import requests
from bs4 import BeautifulSoup


class ForumParser:
    """Парсер форумных сообщений (по умолчанию — quotes.toscrape.com)."""

    DEFAULT_USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    def __init__(self, user_agent: Optional[str] = None, timeout: int = 10) -> None:
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": user_agent or self.DEFAULT_USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9,ru;q=0.8",
            }
        )

    # ---------- скачивание ----------

    def fetch_html(self, url: str) -> str:
        """Скачивает HTML по URL и возвращает его как строку."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.text

    # ---------- парсинг ----------

    def parse_page(self, url: str) -> list[dict]:
        """Скачивает страницу и парсит её."""
        return self.parse_html(self.fetch_html(url))

    def parse_html(self, html: str) -> list[dict]:
        """Парсит готовую HTML-строку (используется и в тестах)."""
        soup = BeautifulSoup(html, "lxml")
        items = soup.select("div.quote")

        result: list[dict] = []
        for idx, item in enumerate(items, start=1):
            data = self._parse_item(item, fallback_id=idx)
            if data is not None:
                result.append(data)
        return result

    def _parse_item(self, item, fallback_id: int) -> Optional[dict]:
        """Извлекает одно сообщение. Возвращает None, если разметка не та."""
        text_el = item.select_one("span.text")
        author_el = item.select_one("small.author")

        if text_el is None or author_el is None:
            return None

        return {
            "id": self._extract_id(item, fallback_id),
            "name": author_el.get_text(strip=True),
            "message": text_el.get_text(strip=True),
        }

    @staticmethod
    def _extract_id(element, fallback: int) -> int:
        """Пытается достать ID из атрибутов/ссылок, иначе возвращает fallback."""
        # 1) Прямые data-атрибуты
        for attr in ("data-id", "data-post-id", "data-comment-id", "data-quote-id"):
            val = element.get(attr)
            if val:
                try:
                    return int(val)
                except (TypeError, ValueError):
                    pass

        # 2) id="post-123" / id="comment-456"
        el_id = element.get("id") or ""
        m = re.search(r"(\d+)", el_id)
        if m:
            return int(m.group(1))

        # 3) ссылки вида /post/123, /comment/123, /quote/123, /topic/123
        for a in element.find_all("a", href=True):
            m = re.search(r"/(?:post|comment|quote|msg|topic)/(\d+)", a["href"])
            if m:
                return int(m.group(1))

        # 4) fallback — порядковый номер
        return fallback

    # ---------- сохранение ----------

    def save_to_db(
        self,
        parsed_data: list[dict],
        repository,
        skip_duplicates: bool = True,
    ) -> int:
        """
        Сохраняет распарсенные записи в БД через repository.add().

        :param skip_duplicates: если True — дубликаты по id молча пропускаются.
        :return: количество успешно сохранённых записей.
        """
        saved = 0
        for item in parsed_data:
            try:
                repository.add(item["id"], item["name"], item["message"])
                saved += 1
            except sqlite3.IntegrityError:
                if not skip_duplicates:
                    raise
        return saved