import unittest

from src.services.ticket_manager import TicketManager
from src.storage.memory import MemoryStorage


class TicketManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manager = TicketManager(MemoryStorage())

    def test_create_and_retrieve_ticket(self) -> None:
        ticket = self.manager.create_ticket("Printer", "It is jammed")

        self.assertEqual(1, ticket.id)
        self.assertEqual("Printer", self.manager.get_ticket_by_id(1).title)
        self.assertEqual(1, len(self.manager.get_all_tickets()))

    def test_ids_remain_unique_after_delete(self) -> None:
        first = self.manager.create_ticket("First", "Description")
        self.manager.delete_ticket(first.id)
        second = self.manager.create_ticket("Second", "Description")

        self.assertEqual(2, second.id)

    def test_search_is_case_insensitive(self) -> None:
        self.manager.create_ticket("Email Problem", "Cannot sign in")
        self.manager.create_ticket("Printer", "Out of paper")

        results = self.manager.search_tickets("EMAIL")

        self.assertEqual(["Email Problem"], [ticket.title for ticket in results])

    def test_update_ticket(self) -> None:
        ticket = self.manager.create_ticket("Old title", "Old description")

        self.assertTrue(
            self.manager.update_ticket(ticket.id, "New title", "New description")
        )
        updated = self.manager.get_ticket_by_id(ticket.id)
        self.assertEqual("New title", updated.title)
        self.assertEqual("New description", updated.description)

    def test_close_ticket(self) -> None:
        ticket = self.manager.create_ticket("Account", "Locked")

        self.assertTrue(self.manager.close_ticket(ticket.id))
        self.assertEqual("Closed", self.manager.get_ticket_by_id(ticket.id).status)

    def test_delete_ticket(self) -> None:
        ticket = self.manager.create_ticket("Delete me", "No longer needed")

        self.assertTrue(self.manager.delete_ticket(ticket.id))
        self.assertIsNone(self.manager.get_ticket_by_id(ticket.id))
        self.assertFalse(self.manager.delete_ticket(ticket.id))

    def test_missing_ticket_operations_return_false(self) -> None:
        self.assertFalse(self.manager.close_ticket(999))
        self.assertFalse(self.manager.update_ticket(999, "Title", "Description"))

    def test_empty_required_fields_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.manager.create_ticket("", "Description")

    def test_returned_collection_does_not_expose_storage(self) -> None:
        self.manager.create_ticket("Safe", "Stored")
        tickets = self.manager.get_all_tickets()
        tickets.clear()

        self.assertEqual(1, len(self.manager.get_all_tickets()))


if __name__ == "__main__":
    unittest.main()
