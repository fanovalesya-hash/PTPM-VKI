"""Тесты для ForumParser.

Используем локальную HTML-фикстуру fixtures/quotes_page.html,
чтобы тесты не зависели от интернета и стабильности сайта.
"""

import os
import sqlite3
import unittest
from unittest.mock import patch

from src.database import DatabaseRepository
from src.parser import ForumParser


FIXTURE_PATH = os.path.join(
    os.path.dirname(__file__), "..", "fixtures", "quotes_page.html"
)


def load_fixture() -> str:
    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        return f.read()


class TestForumParser(unittest.TestCase):

    def setUp(self) -> None:
        self.parser = ForumParser()
        self.html = load_fixture()

    # ============================================================
    # parse_html() — офлайн, на фикстуре
    # ============================================================

    def test_parse_html_extracts_all_items(self) -> None:
        """Парсит все записи из фикстуры и корректно извлекает поля."""
        data = self.parser.parse_html(self.html)

        self.assertEqual(len(data), 3)

        first = data[0]
        self.assertEqual(first["id"], 101)  # из data-id
        self.assertEqual(first["name"], "Albert Einstein")
        self.assertIn("process of our thinking", first["message"])

        third = data[2]
        self.assertEqual(third["id"], 103)
        self.assertEqual(third["name"], "Albert Einstein")

    def test_parse_html_extracts_ids_from_data_attributes(self) -> None:
        """ID берётся из data-id, если атрибут присутствует."""
        data = self.parser.parse_html(self.html)
        self.assertEqual([d["id"] for d in data], [101, 102, 103])

    def test_parse_html_fallback_id_when_no_attributes(self) -> None:
        """Если data-id нет — ID берётся как порядковый номер."""
        html_no_id = self.html.replace(' data-id="101"', "")
        html_no_id = html_no_id.replace(' data-id="102"', "")
        html_no_id = html_no_id.replace(' data-id="103"', "")

        data = self.parser.parse_html(html_no_id)
        self.assertEqual([d["id"] for d in data], [1, 2, 3])

    def test_parse_html_empty_html(self) -> None:
        """Пустая страница без .quote даёт пустой список."""
        self.assertEqual(self.parser.parse_html("<html><body></body></html>"), [])

    # ============================================================
    # save_to_db()
    # ============================================================

    def test_save_to_db_persists_all_items(self) -> None:
        """Все распарсенные записи сохраняются в БД."""
        data = self.parser.parse_html(self.html)
        repo = DatabaseRepository(":memory:")
        try:
            saved = self.parser.save_to_db(data, repo)
            self.assertEqual(saved, 3)
            self.assertEqual(repo.get_by_id(101)["name"], "Albert Einstein")
            self.assertEqual(len(repo.get_by_name("Albert Einstein")), 2)
        finally:
            repo.close()

    def test_save_to_db_skips_duplicates(self) -> None:
        """Повторное сохранение не падает, дубликаты пропускаются."""
        data = self.parser.parse_html(self.html)
        repo = DatabaseRepository(":memory:")
        try:
            self.assertEqual(self.parser.save_to_db(data, repo), 3)
            self.assertEqual(self.parser.save_to_db(data, repo), 0)
        finally:
            repo.close()

    def test_save_to_db_raises_when_skip_duplicates_false(self) -> None:
        """Если skip_duplicates=False — повторное сохранение падает."""
        data = self.parser.parse_html(self.html)
        repo = DatabaseRepository(":memory:")
        try:
            self.parser.save_to_db(data, repo)
            with self.assertRaises(sqlite3.IntegrityError):
                self.parser.save_to_db(data, repo, skip_duplicates=False)
        finally:
            repo.close()

    # ============================================================
    # User-Agent
    # ============================================================

    def test_user_agent_header_is_set(self) -> None:
        """Session должен содержать User-Agent."""
        self.assertIn("User-Agent", self.parser.session.headers)
        self.assertIn("Mozilla", self.parser.session.headers["User-Agent"])

    @patch("src.parser.requests.Session.get")
    def test_fetch_html_passes_headers(self, mock_get) -> None:
        """fetch_html использует session.get (а значит и заголовки)."""
        mock_get.return_value.text = "<html></html>"
        mock_get.return_value.raise_for_status = lambda: None

        html = self.parser.fetch_html("https://example.com")
        self.assertEqual(html, "<html></html>")
        mock_get.assert_called_once()
        # Проверяем, что User-Agent реально уходит в запросе
        self.assertIn("User-Agent", self.parser.session.headers)


if __name__ == "__main__":
    unittest.main()