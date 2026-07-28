from dataclasses import dataclass
from math import ceil
from typing import Any

from src.models.ticket import CATEGORIES, PRIORITIES, Ticket
from src.storage.base import TicketStorage


@dataclass(frozen=True)
class TicketPage:
    items: list[Ticket]
    page: int
    per_page: int
    total: int
    pages: int

    @property
    def has_previous(self) -> bool:
        return self.page > 1

    @property
    def has_next(self) -> bool:
        return self.page < self.pages


class TicketManager:
    def __init__(self, storage: TicketStorage) -> None:
        self.storage = storage

    @staticmethod
    def validate_ticket_data(
        title: str,
        description: str,
        priority: str,
        category: str,
    ) -> dict[str, str]:
        errors: dict[str, str] = {}
        if not title.strip():
            errors["title"] = "Title is required."
        if not description.strip():
            errors["description"] = "Description is required."
        if priority not in PRIORITIES:
            errors["priority"] = "Select a valid priority."
        if category not in CATEGORIES:
            errors["category"] = "Select a valid category."
        return errors

    @classmethod
    def _validated_values(
        cls,
        title: str,
        description: str,
        priority: str,
        category: str,
    ) -> tuple[str, str, str, str]:
        errors = cls.validate_ticket_data(
            title, description, priority, category
        )
        if errors:
            raise ValueError(" ".join(errors.values()))
        return title.strip(), description.strip(), priority, category

    def create_ticket(
        self,
        title: str,
        description: str,
        priority: str = "Medium",
        category: str = "Other",
    ) -> Ticket:
        title, description, priority, category = self._validated_values(
            title, description, priority, category
        )
        return self.storage.add_ticket(
            Ticket(
                None,
                title,
                description,
                priority=priority,
                category=category,
            )
        )

    def get_all_tickets(self) -> list[Ticket]:
        return self.storage.get_all_tickets()

    def get_ticket_by_id(self, ticket_id: int) -> Ticket | None:
        return self.storage.get_ticket_by_id(ticket_id)

    def search_tickets(self, query: str) -> list[Ticket]:
        return self.storage.search_tickets(query)

    def close_ticket(self, ticket_id: int) -> bool:
        ticket = self.get_ticket_by_id(ticket_id)
        if ticket is None:
            return False
        ticket.close()
        return self.storage.update_ticket(ticket)

    def reopen_ticket(self, ticket_id: int) -> bool:
        ticket = self.get_ticket_by_id(ticket_id)
        if ticket is None:
            return False
        ticket.reopen()
        return self.storage.update_ticket(ticket)

    def update_ticket(
        self,
        ticket_id: int,
        title: str,
        description: str,
        priority: str | None = None,
        category: str | None = None,
    ) -> bool:
        ticket = self.get_ticket_by_id(ticket_id)
        if ticket is None:
            return False
        title, description, priority, category = self._validated_values(
            title,
            description,
            priority or ticket.priority,
            category or ticket.category,
        )
        ticket.title = title
        ticket.description = description
        ticket.priority = priority
        ticket.category = category
        ticket.touch()
        return self.storage.update_ticket(ticket)

    def delete_ticket(self, ticket_id: int) -> bool:
        return self.storage.delete_ticket(ticket_id)

    @staticmethod
    def _filter(
        tickets: list[Ticket],
        status: str | None = None,
        priority: str | None = None,
        category: str | None = None,
    ) -> list[Ticket]:
        if status in {"Open", "Closed"}:
            tickets = [ticket for ticket in tickets if ticket.status == status]
        if priority in PRIORITIES:
            tickets = [
                ticket for ticket in tickets if ticket.priority == priority
            ]
        if category in CATEGORIES:
            tickets = [
                ticket for ticket in tickets if ticket.category == category
            ]
        return tickets

    def filter_tickets(
        self,
        status: str | None = None,
        priority: str | None = None,
        category: str | None = None,
    ) -> list[Ticket]:
        return self._filter(
            self.get_all_tickets(), status, priority, category
        )

    def find_tickets(
        self,
        query: str = "",
        status: str | None = None,
        priority: str | None = None,
        category: str | None = None,
        sort: str = "newest",
    ) -> list[Ticket]:
        tickets = (
            self.search_tickets(query.strip())
            if query.strip()
            else self.get_all_tickets()
        )
        tickets = self._filter(tickets, status, priority, category)
        priority_rank = {
            "Critical": 0,
            "High": 1,
            "Medium": 2,
            "Low": 3,
        }
        sorters = {
            "newest": lambda ticket: (-ticket.created_at.timestamp(), -ticket.id),
            "oldest": lambda ticket: (ticket.created_at.timestamp(), ticket.id),
            "priority": lambda ticket: (
                priority_rank[ticket.priority],
                -ticket.created_at.timestamp(),
            ),
            "status": lambda ticket: (
                ticket.status != "Open",
                -ticket.created_at.timestamp(),
            ),
        }
        return sorted(tickets, key=sorters.get(sort, sorters["newest"]))

    def paginate_tickets(
        self,
        query: str = "",
        status: str | None = None,
        priority: str | None = None,
        category: str | None = None,
        sort: str = "newest",
        page: int = 1,
        per_page: int = 10,
    ) -> TicketPage:
        tickets = self.find_tickets(
            query, status, priority, category, sort
        )
        per_page = max(1, min(per_page, 100))
        pages = max(1, ceil(len(tickets) / per_page))
        page = max(1, min(page, pages))
        start = (page - 1) * per_page
        return TicketPage(
            items=tickets[start : start + per_page],
            page=page,
            per_page=per_page,
            total=len(tickets),
            pages=pages,
        )

    def get_dashboard_statistics(
        self, recent_limit: int = 5
    ) -> dict[str, Any]:
        tickets = self.get_all_tickets()
        return {
            "total": len(tickets),
            "open": sum(ticket.status == "Open" for ticket in tickets),
            "closed": sum(ticket.status == "Closed" for ticket in tickets),
            "critical": sum(
                ticket.priority == "Critical" for ticket in tickets
            ),
            "by_priority": {
                value: sum(ticket.priority == value for ticket in tickets)
                for value in PRIORITIES
            },
            "by_category": {
                value: sum(ticket.category == value for ticket in tickets)
                for value in CATEGORIES
            },
            "recent": sorted(
                tickets,
                key=lambda ticket: ticket.created_at,
                reverse=True,
            )[:recent_limit],
        }
