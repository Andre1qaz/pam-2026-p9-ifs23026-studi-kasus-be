from flask import Flask
from flask_cors import CORS
from app.extensions import Base, engine
from app.routes.shoe_routes import shoe_bp
from app.routes.auth_routes import auth_bp
from app.services.auth_service import seed_users
from app.services.shoe_service import seed_shoes


def create_app():
    app = Flask(__name__)
    app.secret_key = "sole-ai-pam-2026-ifs23026-secret"

    CORS(app, supports_credentials=True)

    # Buat semua tabel
    Base.metadata.create_all(bind=engine)

    # Seed data awal
    seed_users()
    seed_shoes()

    # Register blueprint
    app.register_blueprint(shoe_bp)
    app.register_blueprint(auth_bp)

    return app
