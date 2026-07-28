# HelpDesk Ticket System

A small, dependency-free Python help desk application with a command-line
interface and persistent SQLite storage.

## Current Version

**v0.2 — Storage and persistence**

## Features

- Create and list tickets
- View ticket details
- Search ticket titles (case-insensitive)
- Update ticket titles and descriptions
- Close tickets
- Delete tickets with confirmation
- Preserve tickets between runs in a local SQLite database
- Handle missing or invalid input without terminating the application

## Architecture

The CLI handles user interaction, `TicketManager` contains ticket business
logic, and storage implementations handle IDs and persistence:

```text
CLI -> TicketManager -> TicketStorage -> MemoryStorage
                                     -> SQLiteStorage
```

`main.py` uses `SQLiteStorage` by default. Tests inject `MemoryStorage`, so they
are fast and never access the production database. See
[ARCHITECTURE.md](ARCHITECTURE.md) for more detail.

## SQLite Persistence

On first run, the application creates `data/tickets.db` and its `tickets`
table automatically. The database stores each ticket's ID, title, description,
status, and creation timestamp. The local `data/` directory is ignored by Git.

## Project Structure

```text
helpdesk-ticket-system/
|-- main.py
|-- src/
|   |-- models/ticket.py
|   |-- services/ticket_manager.py
|   |-- storage/
|   |   |-- base.py
|   |   |-- memory.py
|   |   `-- sqlite.py
|   `-- ui/menu.py
|-- tests/
|   |-- test_ticket_manager.py
|   `-- test_sqlite_storage.py
|-- ARCHITECTURE.md
|-- CHANGELOG.md
|-- ROADMAP.md
`-- TASKS.md
```

## Run

Python 3.10 or newer is required. No third-party packages are needed.

```console
python main.py
```

## Test

Run the complete test suite from the project root:

```console
python -m unittest discover -s tests -v
```
