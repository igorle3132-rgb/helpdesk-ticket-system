import unittest

from src.services.ticket_manager import TicketManager
from src.storage.memory import MemoryStorage


class TicketManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manager = TicketManager(MemoryStorage())

    def test_create_and_retrieve_ticket(self) -> None:
        ticket = self.manager.create_ticket(
            "Printer", "It is jammed", "High", "Hardware"
        )

        self.assertEqual(1, ticket.id)
        self.assertEqual("High", ticket.priority)
        self.assertEqual("Hardware", ticket.category)
        self.assertEqual(ticket.created_at, ticket.updated_at)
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

    def test_search_includes_description(self) -> None:
        self.manager.create_ticket("Account issue", "Cannot access email")

        results = self.manager.search_tickets("EMAIL")

        self.assertEqual(["Account issue"], [ticket.title for ticket in results])

    def test_update_ticket(self) -> None:
        ticket = self.manager.create_ticket("Old title", "Old description")

        self.assertTrue(
            self.manager.update_ticket(ticket.id, "New title", "New description")
        )
        updated = self.manager.get_ticket_by_id(ticket.id)
        self.assertEqual("New title", updated.title)
        self.assertEqual("New description", updated.description)
        self.assertGreaterEqual(updated.updated_at, ticket.updated_at)

    def test_close_ticket(self) -> None:
        ticket = self.manager.create_ticket("Account", "Locked")

        self.assertTrue(self.manager.close_ticket(ticket.id))
        self.assertEqual("Closed", self.manager.get_ticket_by_id(ticket.id).status)

    def test_reopen_ticket(self) -> None:
        ticket = self.manager.create_ticket("Account", "Locked")
        self.manager.close_ticket(ticket.id)

        self.assertTrue(self.manager.reopen_ticket(ticket.id))
        self.assertEqual("Open", self.manager.get_ticket_by_id(ticket.id).status)

    def test_filter_and_dashboard_statistics(self) -> None:
        first = self.manager.create_ticket(
            "First", "Open ticket", "Critical", "Network"
        )
        second = self.manager.create_ticket(
            "Second", "Closed ticket", "Low", "Hardware"
        )
        self.manager.close_ticket(second.id)

        self.assertEqual([first.id], [
            ticket.id for ticket in self.manager.filter_tickets("Open")
        ])
        statistics = self.manager.get_dashboard_statistics()
        self.assertEqual(2, statistics["total"])
        self.assertEqual(1, statistics["open"])
        self.assertEqual(1, statistics["closed"])
        self.assertEqual(1, statistics["critical"])
        self.assertEqual(1, statistics["by_priority"]["Critical"])
        self.assertEqual(1, statistics["by_category"]["Network"])
        self.assertEqual(2, len(statistics["recent"]))

    def test_filter_sort_and_paginate(self) -> None:
        for index in range(12):
            self.manager.create_ticket(
                f"Ticket {index:02}",
                "Description",
                "Critical" if index == 0 else "Low",
                "Network" if index % 2 == 0 else "Software",
            )

        filtered = self.manager.find_tickets(
            priority="Critical", category="Network"
        )
        self.assertEqual(["Ticket 00"], [ticket.title for ticket in filtered])
        sorted_tickets = self.manager.find_tickets(sort="priority")
        self.assertEqual("Critical", sorted_tickets[0].priority)
        page = self.manager.paginate_tickets(page=2, per_page=5)
        self.assertEqual(12, page.total)
        self.assertEqual(3, page.pages)
        self.assertEqual(5, len(page.items))
        self.assertTrue(page.has_previous)
        self.assertTrue(page.has_next)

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

    def test_invalid_priority_and_category_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.manager.create_ticket(
                "Title", "Description", "Urgent", "Hardware"
            )
        with self.assertRaises(ValueError):
            self.manager.create_ticket(
                "Title", "Description", "High", "Facilities"
            )

    def test_returned_collection_does_not_expose_storage(self) -> None:
        self.manager.create_ticket("Safe", "Stored")
        tickets = self.manager.get_all_tickets()
        tickets.clear()

        self.assertEqual(1, len(self.manager.get_all_tickets()))


if __name__ == "__main__":
    unittest.main()
