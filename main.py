from src.services.ticket_manager import TicketManager


def show_menu():
    print("\n=== HelpDesk Ticket System v0.1 ===")
    print("1. Create Ticket")
    print("2. View Tickets")
    print("3. Close Ticket")
    print("4. Exit")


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
            ticket_id = int(input("Enter ticket ID to close: "))

            if manager.close_ticket(ticket_id):
                print("Ticket closed.")
            else:
                print("Ticket not found.")

        elif choice == "4":
            print("Goodbye.")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()