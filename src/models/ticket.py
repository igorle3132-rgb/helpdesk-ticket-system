from datetime import datetime


class Ticket:
    def __init__(self, ticket_id, title, description):
        self.id = ticket_id
        self.title = title
        self.description = description
        self.status = "Open"
        self.created_at = datetime.now()

    def close(self):
        self.status = "Closed"

    def __str__(self):
        return f"#{self.id} | {self.title} | {self.status}"