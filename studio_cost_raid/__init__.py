from flask import Flask, jsonify  # explanation - import app class + JSON helper
from config import config_map
from .extensions import db, migrate
from .main import main_bp
from dotenv import load_dotenv
from .teams import teams_bp
import os
from .auth import auth_bp
from .users import users_bp

def handle_404(error):  # explanation - Flask calls this for any 404
    response = {
        "error": {
            "code": "NOT_FOUND",
            "message": "resource not found",
        }
    }
    return jsonify(response), 404

def handle_400(error):  # explanation - Flask calls this for any 400
    response = {
        "error": {
            "code": "BAD_REQUEST",
            "message": "bad request",
        }
    }
    return jsonify(response), 400

def handle_403(error):  # explanation - Flask calls this for any 403
    response = {
        "error": {
            "code": "FORBIDDEN",
            "message": "forbidden",
        }
    }
    return jsonify(response), 403

def handle_405(error):  # explanation - Flask calls this for any 405
    response = {
        "error": {
            "code": "METHOD_NOT_ALLOWED",
            "message": "method not allowed",
        }
    }
    return jsonify(response), 405

load_dotenv()  # explanation - read key=value pairs from .env and add them to environment variables

def create_app(config_name=None):
    # explanation - pick config name from argument, then FLASK_ENV, else "development"
    config_name = config_name or os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)  # explanation - create the Flask app object

    # explanation - hook our JSON handlers into this app
    app.register_error_handler(404, handle_404)
    app.register_error_handler(400, handle_400)
    app.register_error_handler(403, handle_403)
    app.register_error_handler(405, handle_405)

    # explanation - register feature blueprints
    app.register_blueprint(teams_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)

    config_class = config_map[config_name]  # explanation - pick config by name
    app.config.from_object(config_class)    # explanation - load config into app

    if not app.config.get("JWT_SECRET_KEY"):
        raise RuntimeError(
            "JWT_SECRET_KEY is not set. Set it in .env locally, or as an environment "
            "variable on your host before the app will start."
        )

    db.init_app(app)              # explanation - attach SQLAlchemy to this app
    migrate.init_app(app, db)     # explanation - attach Flask-Migrate to this app/db
    app.register_blueprint(main_bp)  # explanation - register misc/health routes

    return app