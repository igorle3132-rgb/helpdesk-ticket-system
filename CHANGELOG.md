# Changelog

## 0.2.0 - 2026-07-28

### Added

- Storage abstraction with memory and SQLite implementations
- Automatic SQLite database and table creation
- Persistent production ticket storage in `data/tickets.db`
- Ticket title and description updates
- Confirmed ticket deletion
- Unit tests for manager operations and SQLite persistence
- Architecture documentation

### Changed

- Inject storage into `TicketManager`
- Move ticket collections and ID allocation out of the manager
- Improve CLI handling for invalid IDs and empty required input
- Allow `Ticket` reconstruction from persisted data
