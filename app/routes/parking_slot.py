
import sqlite3

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for
)

from app.services.parking_slot_service import (
    get_all_parking_areas,
    get_all_parking_slots,
    get_parking_slot_summary,
    create_parking_slot,
    create_bulk_parking_slots
)


parking_slot_bp = Blueprint(
    "parking_slot",
    __name__,
    url_prefix="/parking-slots"
)


@parking_slot_bp.route("/")
def list_slots():
    """Display all registered parking slots."""

    slots = get_all_parking_slots()
    areas = get_all_parking_areas()
    summary = get_parking_slot_summary()

    return render_template(
        "parking_slots/list.html",
        slots=slots,
        areas=areas,
        summary=summary
    )


@parking_slot_bp.route("/add", methods=["GET", "POST"])
def add_slot():
    """Create an individual parking slot."""

    areas = get_all_parking_areas()

    if request.method == "POST":

        area_id_input = request.form.get("area_id", "").strip()
        slot_number = request.form.get("slot_number", "").strip()
        vehicle_type = request.form.get(
            "vehicle_type", ""
        ).strip()

        slot_status = request.form.get(
            "slot_status", "ACTIVE"
        ).strip()

        try:
            area_id = int(area_id_input)

            if not any(
                area["area_id"] == area_id
                for area in areas
            ):
                raise ValueError("Please select a valid parking area.")

            create_parking_slot(
                area_id,
                slot_number,
                vehicle_type,
                slot_status
            )

            flash(
                f"Parking slot {slot_number.upper()} created successfully!",
                "success"
            )

            return redirect(
                url_for("parking_slot.list_slots")
            )

        except ValueError as error:
            flash(str(error), "error")

        except sqlite3.IntegrityError:
            flash(
                "This slot number already exists in the selected parking area.",
                "error"
            )

    return render_template(
        "parking_slots/add.html",
        areas=areas
    )


@parking_slot_bp.route("/bulk-add", methods=["GET", "POST"])
def bulk_add_slots():
    """Generate multiple parking slots."""

    areas = get_all_parking_areas()

    if request.method == "POST":

        area_id_input = request.form.get("area_id", "").strip()
        prefix = request.form.get("prefix", "").strip()

        start_input = request.form.get(
            "start_number", ""
        ).strip()

        end_input = request.form.get(
            "end_number", ""
        ).strip()

        width_input = request.form.get(
            "number_width", "2"
        ).strip()

        vehicle_type = request.form.get(
            "vehicle_type", ""
        ).strip()

        slot_status = request.form.get(
            "slot_status", "ACTIVE"
        ).strip()

        try:
            area_id = int(area_id_input)
            start_number = int(start_input)
            end_number = int(end_input)
            number_width = int(width_input)

            if not any(
                area["area_id"] == area_id
                for area in areas
            ):
                raise ValueError("Please select a valid parking area.")

            if end_number - start_number + 1 > 500:
                raise ValueError(
                    "You can generate a maximum of 500 slots at a time."
                )

            created_slots = create_bulk_parking_slots(
                area_id=area_id,
                prefix=prefix,
                start_number=start_number,
                end_number=end_number,
                vehicle_type=vehicle_type,
                slot_status=slot_status,
                number_width=number_width
            )

            flash(
                f"Successfully created {len(created_slots)} parking slots!",
                "success"
            )

            return redirect(
                url_for("parking_slot.list_slots")
            )

        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "parking_slots/bulk_add.html",
        areas=areas
    )
