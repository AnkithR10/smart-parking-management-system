
from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.services.parking_area_service import (
    get_all_parking_areas,
    create_parking_area
)


parking_area_bp = Blueprint(
    "parking_area",
    __name__,
    url_prefix="/parking-areas"
)


@parking_area_bp.route("/")
def list_areas():
    areas = get_all_parking_areas()

    return render_template(
        "parking_areas/list.html",
        areas=areas
    )


@parking_area_bp.route("/add", methods=["GET", "POST"])
def add_area():

    if request.method == "POST":

        area_name = request.form.get(
            "area_name", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        hourly_rate_input = request.form.get(
            "hourly_rate", ""
        ).strip()

        if not area_name:
            flash("Parking area name is required.", "error")

            return render_template(
                "parking_areas/form.html",
                area=None
            )

        try:
            hourly_rate = float(hourly_rate_input)

            if hourly_rate < 0:
                raise ValueError

        except ValueError:
            flash(
                "Enter a valid non-negative hourly rate.",
                "error"
            )

            return render_template(
                "parking_areas/form.html",
                area=None
            )

        try:
            create_parking_area(
                area_name,
                description,
                hourly_rate
            )

            flash(
                "Parking area created successfully!",
                "success"
            )

            return redirect(
                url_for("parking_area.list_areas")
            )

        except Exception:
            flash(
                "Unable to create parking area. "
                "Check whether the area name already exists.",
                "error"
            )

    return render_template(
        "parking_areas/form.html",
        area=None
    )
