from datetime import datetime
from typing import Optional


class Ticket:
    def __init__(
        self,
        ticket_id: Optional[int],
        title: str,
        description: str,
        status: str = "Open",
        created_at: Optional[datetime] = None,
    ) -> None:
        self.id = ticket_id
        self.title = title
        self.description = description
        self.status = status
        self.created_at = created_at or datetime.now()

    def close(self) -> None:
        self.status = "Closed"

    def __str__(self) -> str:
        return f"#{self.id} | {self.title} | {self.status}"
