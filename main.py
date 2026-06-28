from src.ticket_manager import TicketManager


def main():
    manager = TicketManager()

    ticket = manager.create_ticket(
        title="Printer Offline",
        description="Office printer is not responding."
    )

    print(ticket)

    manager.close_ticket(ticket.id)

    print(ticket)


if __name__ == "__main__":
    main()