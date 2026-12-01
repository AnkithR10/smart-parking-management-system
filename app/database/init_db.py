
from flask import Flask
from app.config import Config
from app.database.db import init_app as init_db_app


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    # Initialize database connection management
    init_db_app(app)

    # Register application routes
    from app.routes.main import main_bp
    app.register_blueprint(main_bp)

    return app
