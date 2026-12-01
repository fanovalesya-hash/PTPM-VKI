"""Модуль работы с базой данных SQLite.

Содержит класс DatabaseRepository — тонкую обёртку над sqlite3
с валидацией входных данных.
"""

import sqlite3
from typing import Optional


# Ограничения из ТЗ
MAX_NAME_LEN = 256
MAX_MESSAGE_LEN = 8096


class DatabaseRepository:
    """Репозиторий для работы с таблицей comments."""

    def __init__(self, db_path: str = ":memory:") -> None:
        """
        :param db_path: путь к файлу БД или ':memory:' для тестов.
        """
        if not isinstance(db_path, str) or not db_path:
            raise ValueError("db_path должен быть непустой строкой")

        self.db_path = db_path
        # check_same_thread=False — чтобы можно было использовать
        # из разных потоков при необходимости (для лабы не критично,
        # но хорошая практика).
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row  # доступ к полям по имени
        self._create_table()

    # ---------- служебное ----------

    def _create_table(self) -> None:
        """Создаёт таблицу comments, если её ещё нет."""
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id      INTEGER PRIMARY KEY,
                name    TEXT NOT NULL,
                message TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    @staticmethod
    def _validate_username(username: str) -> None:
        if not isinstance(username, str):
            raise ValueError("name должен быть строкой")
        if not username:
            raise ValueError("name не может быть пустым")
        if len(username) > MAX_NAME_LEN:
            raise ValueError(
                f"name превышает {MAX_NAME_LEN} символов (получено {len(username)})"
            )

    @staticmethod
    def _validate_message(message: str) -> None:
        if not isinstance(message, str):
            raise ValueError("message должен быть строкой")
        if not message:
            raise ValueError("message не может быть пустым")
        if len(message) > MAX_MESSAGE_LEN:
            raise ValueError(
                f"message превышает {MAX_MESSAGE_LEN} символов "
                f"(получено {len(message)})"
            )

    @staticmethod
    def _validate_id(comment_id: int) -> None:
        # bool — подкласс int, поэтому отсекаем отдельно
        if isinstance(comment_id, bool) or not isinstance(comment_id, int):
            raise ValueError("id должен быть целым числом")

    def close(self) -> None:
        """Закрывает соединение с БД."""
        self._conn.close()

    # ---------- CRUD ----------

    def add(self, comment_id: int, username: str, message: str) -> bool:
        """Добавляет новую запись.

        :raises ValueError: при неверных типах/длинах.
        :raises sqlite3.IntegrityError: при дубликате id.
        :return: True при успехе.
        """
        self._validate_id(comment_id)
        self._validate_username(username)
        self._validate_message(message)

        self._conn.execute(
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
            (comment_id, username, message),
        )
        self._conn.commit()
        return True

    def get_by_id(self, comment_id: int) -> Optional[dict]:
        """Возвращает запись по id или None."""
        self._validate_id(comment_id)

        row = self._conn.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,),
        ).fetchone()

        return dict(row) if row is not None else None

    def get_by_name(self, username: str) -> list[dict]:
        """Возвращает список записей пользователя с указанным name."""
        self._validate_username(username)

        rows = self._conn.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,),
        ).fetchall()

        return [dict(r) for r in rows]

    def update(self, comment_id: int, new_message: str) -> bool:
        """Обновляет message у записи с заданным id.

        :return: True если запись найдена и обновлена, иначе False.
        """
        self._validate_id(comment_id)
        self._validate_message(new_message)

        cur = self._conn.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def delete(self, comment_id: int) -> bool:
        """Удаляет запись по id.

        :return: True если запись была удалена, иначе False.
        """
        self._validate_id(comment_id)

        cur = self._conn.execute(
            "DELETE FROM comments WHERE id = ?", (comment_id,)
        )
        self._conn.commit()
        return cur.rowcount > 0