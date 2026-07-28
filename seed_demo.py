import os
from pathlib import Path

from src.services.ticket_manager import TicketManager
from src.storage.sqlite import SQLiteStorage

DEMO_TICKETS = (
    ("Executive laptop will not boot", "The CFO laptop stops at the encryption screen before Windows loads.", "Critical", "Hardware", "Open"),
    ("VPN disconnects every ten minutes", "Remote staff lose access to internal tools throughout the workday.", "High", "Network", "Open"),
    ("New starter account required", "Create email and application access for a new finance analyst.", "Medium", "Access", "Closed"),
    ("Conference room display flickers", "The HDMI display in Conference Room B intermittently loses signal.", "Medium", "Hardware", "Open"),
    ("Payroll application error", "Payroll export fails with an unexpected validation message.", "Critical", "Software", "Closed"),
    ("Password reset request", "User is locked out after changing their mobile device.", "Low", "Access", "Closed"),
    ("Warehouse Wi-Fi dead zone", "Barcode scanners disconnect near the west loading bay.", "High", "Network", "Open"),
    ("Install approved design software", "Install the licensed design package on the marketing workstation.", "Low", "Software", "Closed"),
    ("Shared mailbox permissions", "The customer success lead needs send-as access to the support mailbox.", "Medium", "Access", "Open"),
    ("Printer leaves black streaks", "The third-floor multifunction printer produces streaked pages.", "Medium", "Hardware", "Open"),
    ("CRM page loads slowly", "Account pages take more than thirty seconds to display.", "High", "Software", "Open"),
    ("Docking station replacement", "USB devices are not detected through the employee docking station.", "Low", "Other", "Closed"),
)


def seed_demo(manager: TicketManager) -> int:
    existing_titles = {
        ticket.title.casefold() for ticket in manager.get_all_tickets()
    }
    created = 0
    for title, description, priority, category, status in DEMO_TICKETS:
        if title.casefold() in existing_titles:
            continue
        ticket = manager.create_ticket(
            title, description, priority, category
        )
        if status == "Closed":
            manager.close_ticket(ticket.id)
        existing_titles.add(title.casefold())
        created += 1
    return created


def main() -> None:
    project_root = Path(__file__).resolve().parent
    database_path = os.environ.get(
        "DATABASE_PATH", str(project_root / "data" / "tickets.db")
    )
    created = seed_demo(TicketManager(SQLiteStorage(database_path)))
    print(f"Demo seed complete: {created} ticket(s) created.")


if __name__ == "__main__":
    main()
