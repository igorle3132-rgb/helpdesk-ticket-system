import tempfile
import unittest
import sqlite3
from pathlib import Path

from src.services.ticket_manager import TicketManager
from src.storage.sqlite import SQLiteStorage


class SQLiteStorageTests(unittest.TestCase):
    def test_migrates_legacy_database_without_losing_tickets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "legacy.db"
            connection = sqlite3.connect(database_path)
            try:
                connection.execute(
                    """
                    CREATE TABLE tickets (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT NOT NULL,
                        status TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                    """
                )
                connection.execute(
                    """
                    INSERT INTO tickets
                    (title, description, status, created_at)
                    VALUES ('Legacy ticket', 'Preserve me', 'Open',
                            '2026-01-02T03:04:05')
                    """
                )
                connection.commit()
            finally:
                connection.close()

            storage = SQLiteStorage(database_path)
            ticket = storage.get_ticket_by_id(1)

            self.assertEqual("Legacy ticket", ticket.title)
            self.assertEqual("Medium", ticket.priority)
            self.assertEqual("Other", ticket.category)
            self.assertEqual(ticket.created_at, ticket.updated_at)
            SQLiteStorage(database_path)
            self.assertEqual(1, len(storage.get_all_tickets()))

    def test_tickets_persist_across_storage_instances(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "tickets.db"
            first_manager = TicketManager(SQLiteStorage(database_path))
            ticket = first_manager.create_ticket("Persistent", "Saved to SQLite")
            first_manager.close_ticket(ticket.id)

            second_manager = TicketManager(SQLiteStorage(database_path))
            loaded = second_manager.get_ticket_by_id(ticket.id)

            self.assertEqual("Persistent", loaded.title)
            self.assertEqual("Saved to SQLite", loaded.description)
            self.assertEqual("Closed", loaded.status)
            self.assertEqual("Medium", loaded.priority)
            self.assertEqual("Other", loaded.category)
            self.assertEqual(ticket.created_at, loaded.created_at)

    def test_all_crud_and_search_operations(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            manager = TicketManager(
                SQLiteStorage(Path(directory) / "tickets.db")
            )
            first = manager.create_ticket("Email access", "Cannot sign in")
            manager.create_ticket("Printer", "Paper jam")

            self.assertEqual(2, len(manager.get_all_tickets()))
            self.assertEqual(
                [first.id],
                [ticket.id for ticket in manager.search_tickets("EMAIL")],
            )
            self.assertTrue(
                manager.update_ticket(
                    first.id, "Email account", "Password reset needed"
                )
            )
            self.assertEqual(
                "Password reset needed",
                manager.get_ticket_by_id(first.id).description,
            )
            self.assertTrue(manager.delete_ticket(first.id))
            self.assertIsNone(manager.get_ticket_by_id(first.id))


if __name__ == "__main__":
    unittest.main()
