from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for
)

from app.services.payment_service import (
    confirm_payment,
    get_payment_details,
    get_payment_summary,
    get_payments
)


payment_bp = Blueprint(
    "payment",
    __name__,
    url_prefix="/payments"
)


@payment_bp.route("/")
def list_payments():
    search = request.args.get("search", "").strip()
    payment_status = request.args.get("status", "").strip().upper()
    payment_method = request.args.get("method", "").strip().upper()

    payments = get_payments(
        search=search,
        payment_status=payment_status,
        payment_method=payment_method
    )

    return render_template(
        "payments/list.html",
        payments=payments,
        summary=get_payment_summary(),
        search=search,
        selected_status=payment_status,
        selected_method=payment_method
    )


@payment_bp.route("/<int:payment_id>")
def payment_details(payment_id):
    payment = get_payment_details(payment_id)

    if payment is None:
        flash("Payment record not found.", "error")
        return redirect(url_for("payment.list_payments"))

    return render_template(
        "payments/details.html",
        payment=payment
    )


@payment_bp.route("/<int:payment_id>/confirm", methods=["POST"])
def confirm_payment_record(payment_id):
    try:
        result = confirm_payment(payment_id)
        flash(
            f"Payment #{result['payment_id']} confirmed successfully. "
            f"Payment status: {result['payment_status']}.",
            "success"
        )
    except ValueError as error:
        flash(str(error), "error")

    return redirect(
        url_for("payment.payment_details", payment_id=payment_id)
    )
