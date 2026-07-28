from copy import deepcopy
from typing import Optional

from src.models.ticket import Ticket
from src.storage.base import TicketStorage


class MemoryStorage(TicketStorage):
    def __init__(self) -> None:
        self._tickets: dict[int, Ticket] = {}
        self._next_id = 1

    def add_ticket(self, ticket: Ticket) -> Ticket:
        stored = deepcopy(ticket)
        stored.id = self._next_id
        self._next_id += 1
        self._tickets[stored.id] = stored
        return deepcopy(stored)

    def get_all_tickets(self) -> list[Ticket]:
        return [deepcopy(ticket) for ticket in self._tickets.values()]

    def get_ticket_by_id(self, ticket_id: int) -> Optional[Ticket]:
        ticket = self._tickets.get(ticket_id)
        return deepcopy(ticket) if ticket is not None else None

    def update_ticket(self, ticket: Ticket) -> bool:
        if ticket.id is None or ticket.id not in self._tickets:
            return False
        self._tickets[ticket.id] = deepcopy(ticket)
        return True

    def delete_ticket(self, ticket_id: int) -> bool:
        return self._tickets.pop(ticket_id, None) is not None

    def search_tickets(self, query: str) -> list[Ticket]:
        lowered_query = query.lower()
        return [
            deepcopy(ticket)
            for ticket in self._tickets.values()
            if lowered_query in ticket.title.lower()
            or lowered_query in ticket.description.lower()
        ]
