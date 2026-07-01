from src.models.ticket import Ticket


class TicketManager:
    def __init__(self):
        self.tickets = []
        self.next_id = 1
        
    def search_tickets(self, query):
        results = []

        for ticket in self.tickets:
            if query.lower() in ticket.title.lower():
                results.append(ticket)

        return results

    def create_ticket(self, title, description):
        ticket = Ticket(
            ticket_id=self.next_id,
            title=title,
            description=description
        )
        self.tickets.append(ticket)
        self.next_id += 1
        return ticket

    def get_all_tickets(self):
        return self.tickets

    def get_ticket_by_id(self, ticket_id):
        for ticket in self.tickets:
            if ticket.id == ticket_id:
                return ticket
        return None

    def close_ticket(self, ticket_id):
        ticket = self.get_ticket_by_id(ticket_id)

        if ticket is None:
            return False

        ticket.close()
        return True