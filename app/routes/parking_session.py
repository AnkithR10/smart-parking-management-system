
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for
)

from app.services.parking_session_service import (
    get_entry_form_data,
    get_active_parking_sessions,
    create_parking_session,
    complete_parking_session
)


parking_session_bp = Blueprint(
    "parking_session",
    __name__,
    url_prefix="/parking-sessions"
)


@parking_session_bp.route("/")
def list_sessions():
    sessions = get_active_parking_sessions()

    return render_template(
        "parking_sessions/list.html",
        sessions=sessions,
        total_active=len(sessions)
    )


@parking_session_bp.route("/entry", methods=["GET", "POST"])
def create_session():
    form_data = get_entry_form_data()

    if request.method == "POST":
        vehicle_id = request.form.get("vehicle_id", "").strip()
        slot_id = request.form.get("slot_id", "").strip()
        user_id = request.form.get("user_id", "").strip()

        try:
            session_id = create_parking_session(
                vehicle_id,
                slot_id,
                user_id
            )

            flash(
                f"Parking session #{session_id} created successfully!",
                "success"
            )

            return redirect(
                url_for("parking_session.list_sessions")
            )

        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "parking_sessions/entry.html",
        vehicles=form_data["vehicles"],
        users=form_data["users"],
        available_slots=form_data["available_slots"]
    )


@parking_session_bp.route("/exit/<int:session_id>", methods=["POST"])
def exit_session(session_id):
    payment_method = request.form.get(
        "payment_method", ""
    ).strip()

    try:
        result = complete_parking_session(
            session_id,
            payment_method
        )

        flash(
            (
                f"Session #{result['session_id']} completed successfully. "
                f"Billable hours: {result['billable_hours']}. "
                f"Parking fee: ₹{result['total_amount']:.2f}. "
                f"Payment method: {result['payment_method']}. "
                f"Payment status: {result['payment_status']}."
            ),
            "success"
        )

    except ValueError as error:
        flash(str(error), "error")

    except Exception:
        flash(
            "An unexpected error occurred while completing "
            "the parking session.",
            "error"
        )

    return redirect(
        url_for("parking_session.list_sessions")
    )
