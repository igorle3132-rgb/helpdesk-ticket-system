from src.models.ticket import Ticket
from src.storage.base import TicketStorage


class TicketManager:
    def __init__(self, storage: TicketStorage) -> None:
        self.storage = storage

    def search_tickets(self, query: str) -> list[Ticket]:
        return self.storage.search_tickets(query)

    def create_ticket(self, title: str, description: str) -> Ticket:
        title = title.strip()
        description = description.strip()
        if not title or not description:
            raise ValueError("Title and description are required.")
        return self.storage.add_ticket(Ticket(None, title, description))

    def get_all_tickets(self) -> list[Ticket]:
        return self.storage.get_all_tickets()

    def get_ticket_by_id(self, ticket_id: int) -> Ticket | None:
        return self.storage.get_ticket_by_id(ticket_id)

    def close_ticket(self, ticket_id: int) -> bool:
        ticket = self.get_ticket_by_id(ticket_id)
        if ticket is None:
            return False
        ticket.close()
        return self.storage.update_ticket(ticket)

    def update_ticket(
        self, ticket_id: int, title: str, description: str
    ) -> bool:
        ticket = self.get_ticket_by_id(ticket_id)
        if ticket is None:
            return False
        title = title.strip()
        description = description.strip()
        if not title or not description:
            raise ValueError("Title and description are required.")
        ticket.title = title
        ticket.description = description
        return self.storage.update_ticket(ticket)

    def delete_ticket(self, ticket_id: int) -> bool:
        return self.storage.delete_ticket(ticket_id)
