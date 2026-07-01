from src.services.ticket_manager import TicketManager
from src.ui.menu import show_menu


def main():
    manager = TicketManager()

    while True:
        show_menu()
        choice = input("Choose an option: ")

        if choice == "1":
            title = input("Enter ticket title: ")
            description = input("Enter ticket description: ")

            ticket = manager.create_ticket(title, description)
            print(f"Ticket created: {ticket}")

        elif choice == "2":
            tickets = manager.get_all_tickets()

            if not tickets:
                print("No tickets found.")
            else:
                for ticket in tickets:
                    print(ticket)

        elif choice == "3":
            ticket_id = int(input("Enter ticket ID: "))
            ticket = manager.get_ticket_by_id(ticket_id)

            if ticket:
                print("=" * 40)
                print(f"Ticket #{ticket.id}")
                print()
                print("Title:")
                print(ticket.title)
                print()
                print("Description:")
                print(ticket.description)
                print()
                print("Status:")
                print(ticket.status)
                print()
                print("Created At:")
                print(ticket.created_at)
                print("=" * 40)
            else:
                print("Ticket not found.")

        elif choice == "4":
            ticket_id = int(input("Enter ticket ID to close: "))

            if manager.close_ticket(ticket_id):
                print("Ticket closed.")
            else:
                print("Ticket not found.")

        elif choice == "5":
            query = input("Enter search keyword: ")
            results = manager.search_tickets(query)

            if not results:
                print("No matching tickets found.")
            else:
                for ticket in results:
                    print(ticket)

        elif choice == "6":
            print("Goodbye.")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()