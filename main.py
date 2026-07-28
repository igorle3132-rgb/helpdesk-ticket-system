from pathlib import Path

from src.services.ticket_manager import TicketManager
from src.storage.sqlite import SQLiteStorage
from src.ui.menu import show_menu


def read_ticket_id(prompt: str) -> int | None:
    value = input(prompt).strip()
    if not value:
        print("Ticket ID is required.")
        return None
    try:
        return int(value)
    except ValueError:
        print("Ticket ID must be a number.")
        return None


def main() -> None:
    data_directory = Path(__file__).resolve().parent / "data"
    manager = TicketManager(SQLiteStorage(data_directory / "tickets.db"))

    while True:
        show_menu()
        choice = input("Choose an option: ")

        if choice == "1":
            title = input("Enter ticket title: ")
            description = input("Enter ticket description: ")

            try:
                ticket = manager.create_ticket(title, description)
                print(f"Ticket created: {ticket}")
            except ValueError as error:
                print(error)

        elif choice == "2":
            tickets = manager.get_all_tickets()

            if not tickets:
                print("No tickets found.")
            else:
                for ticket in tickets:
                    print(ticket)

        elif choice == "3":
            ticket_id = read_ticket_id("Enter ticket ID: ")
            if ticket_id is None:
                continue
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
                print("Priority:")
                print(ticket.priority)
                print()
                print("Category:")
                print(ticket.category)
                print()
                print("Created At:")
                print(ticket.created_at)
                print()
                print("Updated At:")
                print(ticket.updated_at)
                print("=" * 40)
            else:
                print("Ticket not found.")

        elif choice == "4":
            ticket_id = read_ticket_id("Enter ticket ID to close: ")
            if ticket_id is None:
                continue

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
            ticket_id = read_ticket_id("Enter ticket ID to update: ")
            if ticket_id is None:
                continue
            ticket = manager.get_ticket_by_id(ticket_id)
            if ticket is None:
                print("Ticket not found.")
                continue
            title = input(f"Enter new title [{ticket.title}]: ").strip()
            description = input(
                f"Enter new description [{ticket.description}]: "
            ).strip()
            try:
                manager.update_ticket(
                    ticket_id,
                    title or ticket.title,
                    description or ticket.description,
                )
                print("Ticket updated.")
            except ValueError as error:
                print(error)

        elif choice == "7":
            ticket_id = read_ticket_id("Enter ticket ID to delete: ")
            if ticket_id is None:
                continue
            if manager.get_ticket_by_id(ticket_id) is None:
                print("Ticket not found.")
                continue
            confirmation = input("Delete this ticket? (y/N): ").strip().lower()
            if confirmation == "y":
                manager.delete_ticket(ticket_id)
                print("Ticket deleted.")
            else:
                print("Deletion cancelled.")

        elif choice == "8":
            print("Goodbye.")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
