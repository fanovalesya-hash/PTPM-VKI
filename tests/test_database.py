import sqlite3
import unittest

from src.database import DatabaseRepository, MAX_NAME_LEN, MAX_MESSAGE_LEN


class TestDatabaseRepository(unittest.TestCase):

    def setUp(self) -> None:
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self) -> None:
        self.repo.close()

    def test_add_success(self) -> None:
        result = self.repo.add(1, "alice", "hello")
        self.assertTrue(result)

        row = self.repo.get_by_id(1)
        self.assertEqual(row, {"id": 1, "name": "alice", "message": "hello"})

    def test_add_duplicate_id_raises(self) -> None:
        self.repo.add(1, "alice", "hello")
        with self.assertRaises(sqlite3.IntegrityError):
            self.repo.add(1, "bob", "world")

    def test_add_name_too_long_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.repo.add(1, "x" * (MAX_NAME_LEN + 1), "hello")

    def test_add_message_too_long_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.repo.add(1, "alice", "y" * (MAX_MESSAGE_LEN + 1))

    def test_add_invalid_types_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.repo.add("1", "alice", "hello")
        with self.assertRaises(ValueError):
            self.repo.add(1, 123, "hello")
        with self.assertRaises(ValueError):
            self.repo.add(1, "alice", b"hello")

    def test_get_by_id_found(self) -> None:
        self.repo.add(42, "bob", "hi")
        row = self.repo.get_by_id(42)
        self.assertIsNotNone(row)
        self.assertEqual(row["name"], "bob")
        self.assertEqual(row["message"], "hi")

    def test_get_by_id_missing_returns_none(self) -> None:
        self.assertIsNone(self.repo.get_by_id(999))

    def test_get_by_name_returns_all_matching(self) -> None:
        self.repo.add(1, "alice", "first")
        self.repo.add(2, "alice", "second")
        self.repo.add(3, "bob", "other")

        rows = self.repo.get_by_name("alice")
        self.assertEqual(len(rows), 2)
        self.assertEqual({r["id"] for r in rows}, {1, 2})

    def test_get_by_name_unknown_returns_empty_list(self) -> None:
        self.assertEqual(self.repo.get_by_name("nobody"), [])

    def test_update_success(self) -> None:
        self.repo.add(1, "alice", "old")
        self.assertTrue(self.repo.update(1, "new"))
        self.assertEqual(self.repo.get_by_id(1)["message"], "new")

    def test_update_missing_id_returns_false(self) -> None:
        self.assertFalse(self.repo.update(999, "anything"))

    def test_update_message_too_long_raises(self) -> None:
        self.repo.add(1, "alice", "old")
        with self.assertRaises(ValueError):
            self.repo.update(1, "z" * (MAX_MESSAGE_LEN + 1))

    def test_delete_success(self) -> None:
        self.repo.add(1, "alice", "bye")
        self.assertTrue(self.repo.delete(1))
        self.assertIsNone(self.repo.get_by_id(1))

    def test_delete_missing_id_returns_false(self) -> None:
        self.assertFalse(self.repo.delete(999))


if __name__ == "__main__":
    unittest.main()
