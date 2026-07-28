# Changelog

## 1.0.0 - 2026-07-28

### Added

- Ticket priority, category, and updated timestamp
- Non-destructive, repeatable SQLite migration for legacy databases
- Priority/category filters, sorting modes, and pagination
- Critical-ticket and grouped dashboard reporting
- Polished priority badges, category labels, accessible forms, and 500 page
- Loading states and delete confirmation dialog
- Idempotent 12-ticket demo data command
- Development, testing, and production configuration
- Dockerfile, Gunicorn WSGI entry point, and health endpoint
- GitHub Actions test workflow

### Changed

- Centralized ticket validation in `TicketManager`
- Expanded test coverage for release workflows and migration safety
- Updated the CLI details and version while preserving existing operations

## 0.3.0 - 2026-07-28

### Added

- Flask application factory and web route blueprint
- Responsive help desk dashboard with ticket statistics
- Ticket list with title/description search and status filtering
- Web create, detail, edit, close, reopen, and confirmed-delete workflows
- Custom inherited templates, CSS design system, and mobile navigation
- Server-side form validation and custom 404 page
- Automated Flask client tests using isolated memory storage

### Changed

- Expand ticket search to descriptions
- Add reopen, filtering, and dashboard-statistics business operations
- Document separate CLI and web entry points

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
