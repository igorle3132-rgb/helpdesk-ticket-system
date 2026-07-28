from abc import ABC, abstractmethod
from typing import Optional

from src.models.ticket import Ticket


class TicketStorage(ABC):
    @abstractmethod
    def add_ticket(self, ticket: Ticket) -> Ticket:
        """Store a new ticket, assign its ID, and return it."""

    @abstractmethod
    def get_all_tickets(self) -> list[Ticket]:
        """Return all tickets."""

    @abstractmethod
    def get_ticket_by_id(self, ticket_id: int) -> Optional[Ticket]:
        """Return a ticket by ID, or None."""

    @abstractmethod
    def update_ticket(self, ticket: Ticket) -> bool:
        """Persist changes to an existing ticket."""

    @abstractmethod
    def delete_ticket(self, ticket_id: int) -> bool:
        """Delete a ticket by ID."""

    @abstractmethod
    def search_tickets(self, query: str) -> list[Ticket]:
        """Find tickets whose titles or descriptions contain the query."""
