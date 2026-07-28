# Architecture

## Overview

The application uses a small layered architecture with dependency injection:

```text
CLI -> TicketManager -> TicketStorage -> MemoryStorage
                                     -> SQLiteStorage
```

## Layers

### CLI

`main.py` and `src/ui/menu.py` collect and validate interactive input, display
results, and select SQLite as the production storage implementation.

### TicketManager

`src/services/ticket_manager.py` contains business operations such as creating,
updating, and closing tickets. It receives a `TicketStorage` instance through
its constructor and has no collection or database logic.

### Storage

`src/storage/base.py` defines the storage contract: add, list, retrieve, update,
delete, and search tickets.

- `MemoryStorage` stores private copies in memory and is used by unit tests.
- `SQLiteStorage` uses Python's built-in `sqlite3` module and maps database
  rows back to `Ticket` objects.

Storage implementations allocate ticket IDs, ensuring that ID behavior does
not depend on `TicketManager`.

### Model

`src/models/ticket.py` represents a ticket. Its constructor supports both new
tickets and reconstruction with an existing status and creation timestamp.

## Data Flow

For a create request, the CLI passes input to `TicketManager`. The manager
validates it and creates a new model. The selected storage implementation
assigns an ID and persists the ticket, then returns the completed model through
the manager to the CLI.
