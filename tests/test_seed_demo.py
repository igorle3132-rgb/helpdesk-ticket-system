import unittest

from seed_demo import DEMO_TICKETS, seed_demo
from src.services.ticket_manager import TicketManager
from src.storage.memory import MemoryStorage


class DemoSeedTests(unittest.TestCase):
    def test_seed_is_realistic_and_idempotent(self) -> None:
        manager = TicketManager(MemoryStorage())

        self.assertEqual(len(DEMO_TICKETS), seed_demo(manager))
        self.assertGreaterEqual(len(manager.get_all_tickets()), 12)
        self.assertEqual(0, seed_demo(manager))
        self.assertEqual(len(DEMO_TICKETS), len(manager.get_all_tickets()))
        self.assertEqual(
            {"Open", "Closed"},
            {ticket.status for ticket in manager.get_all_tickets()},
        )
        self.assertEqual(
            {"Low", "Medium", "High", "Critical"},
            {ticket.priority for ticket in manager.get_all_tickets()},
        )


if __name__ == "__main__":
    unittest.main()
