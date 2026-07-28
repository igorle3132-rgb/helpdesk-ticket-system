import tempfile
import unittest
from pathlib import Path

from src.services.ticket_manager import TicketManager
from src.storage.sqlite import SQLiteStorage


class SQLiteStorageTests(unittest.TestCase):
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
