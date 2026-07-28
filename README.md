# HelpDesk Ticket System

A portfolio-ready IT support ticket application with a professional Flask
dashboard, a full CLI, SQLite persistence, automated migrations, tests,
Docker packaging, and continuous integration.

## Features

- Create, view, edit, close, reopen, and safely delete tickets
- Priority levels: Low, Medium, High, and Critical
- Categories: Hardware, Software, Network, Access, and Other
- Title and description search
- Status, priority, and category filters
- Newest, oldest, priority, and status sorting
- Pagination that preserves active filters
- Dashboard totals and lightweight priority/category visuals
- Responsive, accessible UI with validation and custom error pages
- SQLite persistence with non-destructive schema migration
- Idempotent realistic demo-data generator
- CLI and Flask interfaces over the same business layer
- Development, testing, and production configuration
- Docker, Gunicorn, health checks, and GitHub Actions

## Architecture

```mermaid
flowchart LR
    CLI[CLI main.py] --> Manager[TicketManager]
    Web[Flask Web UI] --> Manager
    Seed[Demo Seeder] --> Manager
    Manager --> Contract[TicketStorage]
    Contract --> Memory[MemoryStorage]
    Contract --> SQLite[SQLiteStorage]
    SQLite --> DB[(SQLite Database)]
```

Presentation code never accesses SQLite directly. `TicketManager` owns
validation, filtering, sorting, pagination, transitions, and statistics.
Storage implementations own persistence and ID allocation. See
[ARCHITECTURE.md](ARCHITECTURE.md).

## Installation

Python 3.10 or newer is required.

```console
python -m venv .venv
```

Windows:

```console
.venv\Scripts\activate
```

macOS/Linux:

```console
source .venv/bin/activate
```

Install dependencies:

```console
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` if your process manager loads environment files,
then replace the example secret. The application reads environment variables
directly; it does not require a dotenv package.

## Web Usage

Development:

```console
python web.py
```

Open `http://127.0.0.1:5000`. Development debug mode is enabled by the
development configuration.

Production:

```console
set APP_ENV=production
set SECRET_KEY=replace-with-a-long-random-secret
gunicorn --bind 0.0.0.0:8000 wsgi:app
```

Use `export` instead of `set` on macOS/Linux. Production configuration always
disables debug mode. Set `DATABASE_PATH` to override `data/tickets.db`.

Health endpoint:

```text
GET /health
```

## CLI Usage

```console
python main.py
```

The CLI preserves the ticket create, list, detail, update, search, close, and
delete workflows and uses the same default SQLite database as the web app.

## Demo Data

Create 12 realistic, varied IT support tickets:

```console
python seed_demo.py
```

The command is never automatic and is safe to repeat: existing demo titles are
not duplicated. `DATABASE_PATH` can target a different demo database.

To reset the local demo database safely:

1. Stop the CLI and web application.
2. Back up `data/tickets.db` if it contains anything you need.
3. Delete only `data/tickets.db`.
4. Run `python seed_demo.py` again.

Never delete the entire project directory. SQLite recreates the database and
migrates older databases automatically on the next start.

## Testing

```console
python -m unittest discover -s tests -v
```

Tests use `MemoryStorage` or temporary SQLite databases and never modify the
production database.

## Docker

Build:

```console
docker build -t helpdesk-ticket-system .
```

Run with a persistent local volume:

```console
docker run --rm -p 8000:8000 -e SECRET_KEY=replace-with-a-long-random-secret -v helpdesk-data:/app/data helpdesk-ticket-system
```

Open `http://127.0.0.1:8000`. The container health check calls `/health`.

## Configuration

| Variable | Purpose | Default |
| --- | --- | --- |
| `APP_ENV` | `development`, `testing`, or `production` | `development` |
| `DATABASE_PATH` | SQLite database location | `data/tickets.db` |
| `SECRET_KEY` | Flask session signing key | Development-only value |

Production refuses to start without `SECRET_KEY`.

## Screenshots

### Dashboard

![HelpDesk dashboard](assets/screenshots/dashboard.jpg)

### Ticket Management

![Ticket list with search and filters](assets/screenshots/tickets.jpg)

### Ticket Details

![HelpDesk ticket details](assets/screenshots/ticket-details.jpg)

### Create Ticket

![Create a new support ticket](assets/screenshots/create-ticket.jpg)

## Roadmap

- Authentication and role-based access
- Assignment and ownership workflows
- Ticket comments and activity history
- Documented REST API

See [ROADMAP.md](ROADMAP.md) for completed sprints.
