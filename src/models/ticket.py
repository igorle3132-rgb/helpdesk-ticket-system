from datetime import datetime
from typing import Optional

PRIORITIES = ("Low", "Medium", "High", "Critical")
CATEGORIES = ("Hardware", "Software", "Network", "Access", "Other")


class Ticket:
    def __init__(
        self,
        ticket_id: Optional[int],
        title: str,
        description: str,
        status: str = "Open",
        priority: str = "Medium",
        category: str = "Other",
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ) -> None:
        self.id = ticket_id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.category = category
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or self.created_at

    def close(self) -> None:
        self.status = "Closed"
        self.touch()

    def reopen(self) -> None:
        self.status = "Open"
        self.touch()

    def touch(self) -> None:
        self.updated_at = datetime.now()

    def __str__(self) -> str:
        return (
            f"#{self.id} | {self.title} | {self.status} | "
            f"{self.priority} | {self.category}"
        )
