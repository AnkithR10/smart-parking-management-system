
from flask import Blueprint, render_template

from app.services.dashboard_service import get_dashboard_stats


main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    """
    Display the main dashboard with live statistics
    retrieved from the SQLite database.
    """

    stats = get_dashboard_stats()

    return render_template(
        "index.html",
        stats=stats
    )