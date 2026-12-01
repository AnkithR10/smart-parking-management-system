
import re
import sqlite3

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for
)

from app.services.vehicle_service import (
    get_all_vehicles,
    get_vehicle_stats,
    get_vehicle_by_id,
    create_vehicle,
    update_vehicle,
    delete_vehicle
)


vehicle_bp = Blueprint(
    "vehicle",
    __name__,
    url_prefix="/vehicles"
)


ALLOWED_VEHICLE_TYPES = {"CAR", "BIKE", "EV"}


def validate_vehicle_form(form):
    """
    Validate vehicle details submitted through the form.
    Returns validated data or an error message.
    """

    registration_number = form.get(
        "registration_number", ""
    ).strip().upper()

    owner_name = form.get(
        "owner_name", ""
    ).strip()

    phone_number = form.get(
        "phone_number", ""
    ).strip()

    vehicle_type = form.get(
        "vehicle_type", ""
    ).strip().upper()

    if not registration_number:
        return None, "Vehicle registration number is required."

    if len(registration_number) > 20:
        return None, "Registration number cannot exceed 20 characters."

    if not re.fullmatch(r"[A-Z0-9 -]+", registration_number):
        return None, "Registration number contains invalid characters."

    if not owner_name:
        return None, "Owner name is required."

    if len(owner_name) > 100:
        return None, "Owner name cannot exceed 100 characters."

    if not phone_number:
        return None, "Phone number is required."

    if not re.fullmatch(r"[0-9]{10}", phone_number):
        return None, "Enter a valid 10-digit phone number."

    if vehicle_type not in ALLOWED_VEHICLE_TYPES:
        return None, "Select a valid vehicle type."

    return {
        "registration_number": registration_number,
        "owner_name": owner_name,
        "phone_number": phone_number,
        "vehicle_type": vehicle_type
    }, None


@vehicle_bp.route("/")
def list_vehicles():
    """Display registered vehicles and database-wide statistics."""

    search_query = request.args.get(
        "search", ""
    ).strip()

    vehicles = get_all_vehicles(search_query)

    # Statistics are always calculated from the entire database.
    stats = get_vehicle_stats()

    return render_template(
        "vehicles/list.html",
        vehicles=vehicles,
        search_query=search_query,
        stats=stats
    )


@vehicle_bp.route("/add", methods=["GET", "POST"])
def add_vehicle():
    """Display the registration form and process new vehicles."""

    if request.method == "POST":

        vehicle_data, error = validate_vehicle_form(request.form)

        if error:
            flash(error, "error")

            return render_template(
                "vehicles/form.html",
                vehicle=None,
                form_data=request.form
            )

        try:
            create_vehicle(**vehicle_data)

            flash(
                "Vehicle registered successfully!",
                "success"
            )

            return redirect(
                url_for("vehicle.list_vehicles")
            )

        except sqlite3.IntegrityError:
            from app.database.db import get_db
            get_db().rollback()

            flash(
                "This vehicle registration number already exists.",
                "error"
            )

        except sqlite3.Error:
            from app.database.db import get_db
            get_db().rollback()

            flash(
                "A database error occurred while registering the vehicle.",
                "error"
            )

        return render_template(
            "vehicles/form.html",
            vehicle=None,
            form_data=request.form
        )

    return render_template(
        "vehicles/form.html",
        vehicle=None,
        form_data={}
    )


@vehicle_bp.route("/edit/<int:vehicle_id>", methods=["GET", "POST"])
def edit_vehicle(vehicle_id):
    """Edit an existing vehicle."""

    vehicle = get_vehicle_by_id(vehicle_id)

    if vehicle is None:
        abort(404)

    if request.method == "POST":

        vehicle_data, error = validate_vehicle_form(request.form)

        if error:
            flash(error, "error")

            return render_template(
                "vehicles/form.html",
                vehicle=vehicle,
                form_data=request.form
            )

        try:
            update_vehicle(
                vehicle_id=vehicle_id,
                **vehicle_data
            )

            flash(
                "Vehicle details updated successfully!",
                "success"
            )

            return redirect(
                url_for("vehicle.list_vehicles")
            )

        except sqlite3.IntegrityError:
            from app.database.db import get_db
            get_db().rollback()

            flash(
                "Another vehicle already uses this registration number.",
                "error"
            )

        except sqlite3.Error:
            from app.database.db import get_db
            get_db().rollback()

            flash(
                "A database error occurred while updating the vehicle.",
                "error"
            )

        return render_template(
            "vehicles/form.html",
            vehicle=vehicle,
            form_data=request.form
        )

    return render_template(
        "vehicles/form.html",
        vehicle=vehicle,
        form_data={}
    )


@vehicle_bp.route("/delete/<int:vehicle_id>", methods=["POST"])
def remove_vehicle(vehicle_id):
    """Delete a vehicle only when it has no parking-session history."""

    try:
        success, message = delete_vehicle(vehicle_id)

        if success:
            flash(message, "success")
        else:
            flash(message, "error")

    except sqlite3.Error:
        from app.database.db import get_db
        get_db().rollback()

        flash(
            "A database error occurred while deleting the vehicle.",
            "error"
        )

    return redirect(
        url_for("vehicle.list_vehicles")
    )
