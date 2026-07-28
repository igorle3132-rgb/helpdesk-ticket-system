from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from src.models.ticket import CATEGORIES, PRIORITIES, Ticket
from src.services.ticket_manager import TicketManager

web = Blueprint("web", __name__)


def get_manager() -> TicketManager:
    return current_app.extensions["ticket_manager"]


def get_ticket_or_404(ticket_id: int) -> Ticket:
    ticket = get_manager().get_ticket_by_id(ticket_id)
    if ticket is None:
        abort(404)
    return ticket


def ticket_form_values(ticket: Ticket | None = None) -> dict[str, str]:
    return {
        "title": request.form.get(
            "title", ticket.title if ticket else ""
        ).strip(),
        "description": request.form.get(
            "description", ticket.description if ticket else ""
        ).strip(),
        "priority": request.form.get(
            "priority", ticket.priority if ticket else "Medium"
        ),
        "category": request.form.get(
            "category", ticket.category if ticket else "Other"
        ),
    }


@web.get("/")
def dashboard():
    return render_template(
        "dashboard.html",
        statistics=get_manager().get_dashboard_statistics(),
    )


@web.get("/tickets")
def ticket_list():
    filters = {
        "q": request.args.get("q", "").strip(),
        "status": request.args.get("status", "").strip(),
        "priority": request.args.get("priority", "").strip(),
        "category": request.args.get("category", "").strip(),
        "sort": request.args.get("sort", "newest").strip(),
    }
    try:
        page_number = int(request.args.get("page", "1"))
    except ValueError:
        page_number = 1
    page = get_manager().paginate_tickets(
        query=filters["q"],
        status=filters["status"],
        priority=filters["priority"],
        category=filters["category"],
        sort=filters["sort"],
        page=page_number,
    )
    return render_template(
        "tickets/list.html",
        page=page,
        filters=filters,
        priorities=PRIORITIES,
        categories=CATEGORIES,
    )


@web.route("/tickets/create", methods=["GET", "POST"])
def create_ticket():
    values = ticket_form_values()
    errors: dict[str, str] = {}
    if request.method == "POST":
        errors = get_manager().validate_ticket_data(**values)
        if not errors:
            ticket = get_manager().create_ticket(**values)
            flash("Ticket created successfully.", "success")
            return redirect(url_for("web.ticket_details", ticket_id=ticket.id))
        flash("Please correct the highlighted fields.", "error")
    return render_template(
        "tickets/create.html",
        errors=errors,
        values=values,
        priorities=PRIORITIES,
        categories=CATEGORIES,
    )


@web.get("/tickets/<int:ticket_id>")
def ticket_details(ticket_id: int):
    return render_template(
        "tickets/details.html", ticket=get_ticket_or_404(ticket_id)
    )


@web.route("/tickets/<int:ticket_id>/edit", methods=["GET", "POST"])
def edit_ticket(ticket_id: int):
    ticket = get_ticket_or_404(ticket_id)
    values = ticket_form_values(ticket)
    errors: dict[str, str] = {}
    if request.method == "POST":
        errors = get_manager().validate_ticket_data(**values)
        if not errors:
            get_manager().update_ticket(ticket_id, **values)
            flash("Ticket updated successfully.", "success")
            return redirect(url_for("web.ticket_details", ticket_id=ticket_id))
        flash("Please correct the highlighted fields.", "error")
    return render_template(
        "tickets/edit.html",
        ticket=ticket,
        errors=errors,
        values=values,
        priorities=PRIORITIES,
        categories=CATEGORIES,
    )


@web.post("/tickets/<int:ticket_id>/close")
def close_ticket(ticket_id: int):
    get_ticket_or_404(ticket_id)
    get_manager().close_ticket(ticket_id)
    flash("Ticket closed.", "success")
    return redirect(url_for("web.ticket_details", ticket_id=ticket_id))


@web.post("/tickets/<int:ticket_id>/reopen")
def reopen_ticket(ticket_id: int):
    get_ticket_or_404(ticket_id)
    get_manager().reopen_ticket(ticket_id)
    flash("Ticket reopened.", "success")
    return redirect(url_for("web.ticket_details", ticket_id=ticket_id))


@web.get("/tickets/<int:ticket_id>/delete")
def delete_confirmation(ticket_id: int):
    return render_template(
        "tickets/delete_confirm.html",
        ticket=get_ticket_or_404(ticket_id),
    )


@web.post("/tickets/<int:ticket_id>/delete")
def delete_ticket(ticket_id: int):
    get_ticket_or_404(ticket_id)
    get_manager().delete_ticket(ticket_id)
    flash("Ticket deleted.", "success")
    return redirect(url_for("web.ticket_list"))
