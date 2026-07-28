import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator, Optional

from src.models.ticket import Ticket
from src.storage.base import TicketStorage


class SQLiteStorage(TicketStorage):
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _initialize_database(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL,
                    priority TEXT NOT NULL DEFAULT 'Medium',
                    category TEXT NOT NULL DEFAULT 'Other',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            columns = {
                row["name"]
                for row in connection.execute("PRAGMA table_info(tickets)")
            }
            if "priority" not in columns:
                connection.execute(
                    "ALTER TABLE tickets ADD COLUMN priority TEXT "
                    "NOT NULL DEFAULT 'Medium'"
                )
            if "category" not in columns:
                connection.execute(
                    "ALTER TABLE tickets ADD COLUMN category TEXT "
                    "NOT NULL DEFAULT 'Other'"
                )
            if "updated_at" not in columns:
                connection.execute(
                    "ALTER TABLE tickets ADD COLUMN updated_at TEXT"
                )
                connection.execute(
                    "UPDATE tickets SET updated_at = created_at "
                    "WHERE updated_at IS NULL"
                )

    @staticmethod
    def _row_to_ticket(row: sqlite3.Row) -> Ticket:
        return Ticket(
            ticket_id=row["id"],
            title=row["title"],
            description=row["description"],
            status=row["status"],
            priority=row["priority"],
            category=row["category"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(
                row["updated_at"] or row["created_at"]
            ),
        )

    def add_ticket(self, ticket: Ticket) -> Ticket:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO tickets (
                    title, description, status, priority, category,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket.title,
                    ticket.description,
                    ticket.status,
                    ticket.priority,
                    ticket.category,
                    ticket.created_at.isoformat(),
                    ticket.updated_at.isoformat(),
                ),
            )
            ticket_id = cursor.lastrowid
        return Ticket(
            ticket_id=ticket_id,
            title=ticket.title,
            description=ticket.description,
            status=ticket.status,
            priority=ticket.priority,
            category=ticket.category,
            created_at=ticket.created_at,
            updated_at=ticket.updated_at,
        )

    def get_all_tickets(self) -> list[Ticket]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM tickets ORDER BY id"
            ).fetchall()
        return [self._row_to_ticket(row) for row in rows]

    def get_ticket_by_id(self, ticket_id: int) -> Optional[Ticket]:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM tickets WHERE id = ?", (ticket_id,)
            ).fetchone()
        return self._row_to_ticket(row) if row is not None else None

    def update_ticket(self, ticket: Ticket) -> bool:
        if ticket.id is None:
            return False
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE tickets
                SET title = ?, description = ?, status = ?, priority = ?,
                    category = ?, created_at = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    ticket.title,
                    ticket.description,
                    ticket.status,
                    ticket.priority,
                    ticket.category,
                    ticket.created_at.isoformat(),
                    ticket.updated_at.isoformat(),
                    ticket.id,
                ),
            )
        return cursor.rowcount > 0

    def delete_ticket(self, ticket_id: int) -> bool:
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM tickets WHERE id = ?", (ticket_id,)
            )
        return cursor.rowcount > 0

    def search_tickets(self, query: str) -> list[Ticket]:
        escaped = query.replace("!", "!!").replace("%", "!%").replace("_", "!_")
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM tickets
                WHERE title LIKE ? ESCAPE '!'
                   OR description LIKE ? ESCAPE '!'
                ORDER BY id
                """,
                (f"%{escaped}%", f"%{escaped}%"),
            ).fetchall()
        return [self._row_to_ticket(row) for row in rows]
