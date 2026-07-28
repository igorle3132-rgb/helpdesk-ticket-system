# Architecture

## System Diagram

```mermaid
flowchart LR
    CLI[CLI] --> TM[TicketManager]
    WEB[Flask Blueprint] --> TM
    SEED[Demo Seeder] --> TM
    TM --> TS[TicketStorage contract]
    TS --> MS[MemoryStorage]
    TS --> SS[SQLiteStorage]
    SS --> DB[(tickets.db)]
```

## Responsibilities

### Presentation

- `main.py` provides the preserved CLI.
- `src/web/routes.py` handles HTTP input, responses, redirects, and templates.
- Jinja templates and framework-free static assets provide the responsive UI.
- Routes never query or mutate SQLite directly.

### Business Logic

`TicketManager` centralizes:

- ticket-field validation
- lifecycle operations and timestamp updates
- searching and multi-field filtering
- sorting and pagination
- dashboard statistics and grouping

`TicketPage` is an immutable pagination result used by the web layer.

### Persistence

`TicketStorage` defines CRUD and search operations. `MemoryStorage` provides
isolated test storage. `SQLiteStorage` handles connections, row mapping, schema
creation, and migrations.

On initialization, SQLite storage examines `PRAGMA table_info(tickets)`.
Missing Sprint 4 columns are added individually:

- `priority`, defaulting legacy tickets to `Medium`
- `category`, defaulting legacy tickets to `Other`
- `updated_at`, populated from each ticket's `created_at`

The migration is transactional, additive, repeatable, and does not rebuild or
delete the table.

### Configuration

`src/config.py` supplies development, testing, and production configuration.
The factory accepts an injected manager for tests or constructs SQLite storage
from `DATABASE_PATH`. Production forces debug off and requires `SECRET_KEY`.

### Deployment

`wsgi.py` exposes the production application to Gunicorn. The Docker image
runs Gunicorn and includes an HTTP health check. GitHub Actions installs
dependencies and runs the full unittest suite on pushes and pull requests.

## Data Flow

```text
HTTP/CLI input
  -> presentation validation display
  -> TicketManager validation and business operation
  -> TicketStorage persistence
  -> Ticket model/result
  -> template or CLI output
```
