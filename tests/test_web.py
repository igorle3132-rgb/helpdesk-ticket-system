import unittest

from src.services.ticket_manager import TicketManager
from src.storage.memory import MemoryStorage
from src.web import create_app


class WebApplicationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manager = TicketManager(MemoryStorage())
        self.app = create_app(
            self.manager,
            {"TESTING": True, "SECRET_KEY": "test-secret"},
        )
        self.client = self.app.test_client()

    def create_ticket(
        self, title: str = "Printer issue", description: str = "Paper jam"
    ):
        return self.manager.create_ticket(title, description)

    def test_dashboard_loads(self) -> None:
        self.create_ticket()

        response = self.client.get("/")

        self.assertEqual(200, response.status_code)
        self.assertIn(b"Support dashboard", response.data)
        self.assertIn(b"Total tickets", response.data)

    def test_ticket_list_loads(self) -> None:
        self.create_ticket()

        response = self.client.get("/tickets")

        self.assertEqual(200, response.status_code)
        self.assertIn(b"Printer issue", response.data)

    def test_create_ticket_and_validation(self) -> None:
        invalid = self.client.post(
            "/tickets/create",
            data={"title": "", "description": ""},
        )
        self.assertEqual(200, invalid.status_code)
        self.assertIn(b"Title is required.", invalid.data)
        self.assertEqual([], self.manager.get_all_tickets())

        response = self.client.post(
            "/tickets/create",
            data={
                "title": "Laptop issue",
                "description": "Will not boot",
                "priority": "Critical",
                "category": "Hardware",
            },
        )
        self.assertEqual(302, response.status_code)
        self.assertEqual("/tickets/1", response.headers["Location"])
        self.assertEqual("Laptop issue", self.manager.get_ticket_by_id(1).title)
        self.assertEqual("Critical", self.manager.get_ticket_by_id(1).priority)

    def test_view_ticket_details(self) -> None:
        ticket = self.create_ticket()

        response = self.client.get(f"/tickets/{ticket.id}")

        self.assertEqual(200, response.status_code)
        self.assertIn(b"Paper jam", response.data)

    def test_edit_ticket_and_preserve_invalid_input(self) -> None:
        ticket = self.create_ticket()

        invalid = self.client.post(
            f"/tickets/{ticket.id}/edit",
            data={"title": "Updated title", "description": ""},
        )
        self.assertEqual(200, invalid.status_code)
        self.assertIn(b"Updated title", invalid.data)
        self.assertEqual("Printer issue", self.manager.get_ticket_by_id(1).title)

        response = self.client.post(
            f"/tickets/{ticket.id}/edit",
            data={
                "title": "Updated title",
                "description": "Updated details",
                "priority": "High",
                "category": "Software",
            },
        )
        self.assertEqual(302, response.status_code)
        updated = self.manager.get_ticket_by_id(ticket.id)
        self.assertEqual("Updated title", updated.title)
        self.assertEqual("Updated details", updated.description)
        self.assertEqual("High", updated.priority)
        self.assertEqual("Software", updated.category)

    def test_close_and_reopen_ticket(self) -> None:
        ticket = self.create_ticket()

        closed = self.client.post(f"/tickets/{ticket.id}/close")
        self.assertEqual(302, closed.status_code)
        self.assertEqual("Closed", self.manager.get_ticket_by_id(ticket.id).status)

        reopened = self.client.post(f"/tickets/{ticket.id}/reopen")
        self.assertEqual(302, reopened.status_code)
        self.assertEqual("Open", self.manager.get_ticket_by_id(ticket.id).status)

    def test_search_description_and_status_filter(self) -> None:
        first = self.create_ticket("Email issue", "Cannot authenticate")
        second = self.create_ticket("Printer", "Cannot authenticate device")
        self.manager.close_ticket(second.id)

        searched = self.client.get("/tickets?q=authenticate")
        self.assertIn(b"Email issue", searched.data)
        self.assertIn(b"Printer", searched.data)

        filtered = self.client.get("/tickets?q=authenticate&status=Open")
        self.assertIn(b"Email issue", filtered.data)
        self.assertNotIn(b">Printer</a>", filtered.data)
        self.assertEqual("Open", self.manager.get_ticket_by_id(first.id).status)

    def test_priority_category_sort_and_pagination(self) -> None:
        for index in range(12):
            self.manager.create_ticket(
                f"Request {index:02}",
                "Pagination request",
                "Critical" if index == 0 else "Low",
                "Network" if index % 2 == 0 else "Software",
            )

        filtered = self.client.get(
            "/tickets?priority=Critical&category=Network&sort=priority"
        )
        self.assertIn(b"Request 00", filtered.data)
        self.assertNotIn(b"Request 01", filtered.data)

        second_page = self.client.get(
            "/tickets?q=Pagination&sort=oldest&page=2"
        )
        self.assertEqual(200, second_page.status_code)
        self.assertIn(b"Page 2 of 2", second_page.data)
        self.assertIn(b"q=Pagination", second_page.data)

    def test_invalid_priority_displays_validation_error(self) -> None:
        response = self.client.post(
            "/tickets/create",
            data={
                "title": "Valid title",
                "description": "Valid description",
                "priority": "Emergency",
                "category": "Other",
            },
        )
        self.assertEqual(200, response.status_code)
        self.assertIn(b"Select a valid priority.", response.data)
        self.assertEqual([], self.manager.get_all_tickets())

    def test_delete_requires_confirmation_and_post(self) -> None:
        ticket = self.create_ticket()

        confirmation = self.client.get(f"/tickets/{ticket.id}/delete")
        self.assertEqual(200, confirmation.status_code)
        self.assertIsNotNone(self.manager.get_ticket_by_id(ticket.id))

        response = self.client.post(f"/tickets/{ticket.id}/delete")
        self.assertEqual(302, response.status_code)
        self.assertIsNone(self.manager.get_ticket_by_id(ticket.id))

    def test_invalid_ticket_returns_404(self) -> None:
        for path in (
            "/tickets/999",
            "/tickets/999/edit",
            "/tickets/999/delete",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(404, response.status_code)
                self.assertIn(b"That page could not be found", response.data)

    def test_health_check(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(200, response.status_code)
        self.assertEqual({"status": "ok"}, response.get_json())
        self.assertEqual("application/json", response.content_type)
        self.assertNotIn(b"<!doctype html>", response.data)
        self.assertNotIn(b"HelpDesk", response.data)

    def test_custom_500_page(self) -> None:
        @self.app.get("/test-error")
        def test_error():
            raise RuntimeError("test")

        self.app.config["PROPAGATE_EXCEPTIONS"] = False
        response = self.client.get("/test-error")
        self.assertEqual(500, response.status_code)
        self.assertIn(b"Something went wrong", response.data)


if __name__ == "__main__":
    unittest.main()
