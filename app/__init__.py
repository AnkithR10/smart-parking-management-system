from flask import Flask

from app.config import Config
from app.database.db import init_app as init_db_app


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    # Initialize database connection management.
    init_db_app(app)

    # Dashboard.
    from app.routes.main import main_bp
    app.register_blueprint(main_bp)

    # Parking areas.
    from app.routes.parking_area import parking_area_bp
    app.register_blueprint(parking_area_bp)

    # Parking slots.
    from app.routes.parking_slot import parking_slot_bp
    app.register_blueprint(parking_slot_bp)

    # Vehicles.
    from app.routes.vehicle import vehicle_bp
    app.register_blueprint(vehicle_bp)

    # Parking sessions.
    from app.routes.parking_session import parking_session_bp
    app.register_blueprint(parking_session_bp)

    # Payments.
    from app.routes.payment import payment_bp
    app.register_blueprint(payment_bp)

    return app
