import datetime as dt  # explanation - for UTC now and expiry times
import jwt             # explanation - PyJWT library for encoding tokens
from flask import current_app  # explanation - lets us read app.config inside this file
from flask import Blueprint, request, jsonify  # explanation - import Flask tools for routes and JSON handling
from werkzeug.security import generate_password_hash, check_password_hash  # explanation - hash passwords and verify them
from functools import wraps          # explanation - lets us write decorators that keep the original function metadata
from flask import g                  # explanation - per-request storage (we use g.user_id for “who is calling”)
from flask import request, jsonify, g, current_app

from .extensions import db  # explanation - your SQLAlchemy db instance
from .models import User    # explanation - your User model

def require_auth(fn):
    @wraps(fn)  # explanation - keep original function name/docs for Flask
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")  # explanation - read Authorization header or "" if missing

        if not auth_header.startswith("Bearer "):  # explanation - if no Bearer token is provided
            return (
                jsonify({
                    "error": {
                        "code": "AUTH_REQUIRED",
                        "message": "Authorization: Bearer token required"
                    }
                }),
                401,
            )

        token = auth_header[len("Bearer "):].strip()  # explanation - remove "Bearer " prefix and extra spaces to get the raw JWT

        secret = current_app.config["JWT_SECRET_KEY"]  # explanation - get the secret used to sign tokens from config

        decoded = jwt.decode(token, secret, algorithms=["HS256"])  # explanation - verify the token and turn it into a Python dict of claims

        g.user_id = int(decoded["sub"])  # explanation - store the user id from the token as an integer for this request

        return fn(*args, **kwargs)  # explanation - auth passed, now run the real route

    return wrapper

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")  # explanation - auth blueprint, all routes start with /auth"


@auth_bp.route("/register", methods=["POST"])  # explanation - handle POST /auth/register
def register():
    data = request.get_json(silent=True)  # explanation - try to parse JSON body, return None if invalid
    print("RAW DATA:", request.data)
    print("PARSED JSON:", data)

    # 1) Validate JSON object
    if not isinstance(data, dict):  # explanation - ensure we got a JSON object, not None or other type
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Request body must be a JSON object"
                }
            }),
            400,
        )

    # 2) Extract fields
    email = data.get("email")      # explanation - read email from JSON
    password = data.get("password")  # explanation - read password from JSON

    # 3) Basic validation rules for email and password

    # explanation - email must be a non-empty string and at most 255 chars
    if not isinstance(email, str) or not email.strip():
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Email is required"
                }
            }),
            400,
        )

    if len(email) > 255:
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Email must be at most 255 characters"
                }
            }),
            400,
        )

    # explanation - password must be a string, not empty, length between 8 and 255
    if not isinstance(password, str) or not password:
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Password is required"
                }
            }),
            400,
        )

    if len(password) < 8 or len(password) > 255:
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Password must be between 8 and 255 characters"
                }
            }),
            400,
        )

    # explanation - check if a user with this email already exists
    existing_user = User.query.filter_by(email=email).first()
    if existing_user is not None:
        return (
            jsonify({
                "error": {
                    "code": "EMAIL_TAKEN",
                    "message": "Email is already registered"
                }
            }),
            409,
        )

    # explanation - hash the plaintext password before storing it
    password_hash = generate_password_hash(password)

    # explanation - create a new User instance with email, hashed password
    new_user = User(
        email=email,
        password_hash=password_hash,
    )

    db.session.add(new_user)  # explanation - stage new user for insert
    db.session.commit()       # explanation - write user to the database

    # explanation - return only safe, public user fields (no password or hash)
    return (
        jsonify({
            "user": {
                "id": new_user.id,
                "email": new_user.email,
                "created_at": new_user.created_at.isoformat() if new_user.created_at else None,
            }
        }),
        201,
    )


@auth_bp.route("/login", methods=["POST"])  # explanation - handle POST /auth/login
def login():
    data = request.get_json(silent=True)  # explanation - try to parse JSON body, return None if invalid
    print("RAW DATA:", request.data)
    print("PARSED JSON:", data)

    # 1) Validate JSON object
    if not isinstance(data, dict):  # explanation - ensure we got a JSON object
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Request body must be a JSON object"
                }
            }),
            400,
        )

    # 2) Extract fields
    email = data.get("email")      # explanation - read email from JSON
    password = data.get("password")  # explanation - read password from JSON

    # 3) Validate email like in register
    if not isinstance(email, str) or not email.strip():
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Email is required"
                }
            }),
            400,
        )

    if len(email) > 255:
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Email must be at most 255 characters"
                }
            }),
            400,
        )

    # 4) Validate password like in register
    if not isinstance(password, str) or not password:
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Password is required"
                }
            }),
            400,
        )

    if len(password) < 8 or len(password) > 255:
        return (
            jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Password must be between 8 and 255 characters"
                }
            }),
            400,
        )

    # 5) Look up the user by email
    user = User.query.filter_by(email=email).first()  # explanation - try to find a user row with this email

    # 6) If no such user, return generic 401 (do not reveal which part is wrong)
    if user is None:  # explanation - no user with this email in the database
        return (
            jsonify({
                "error": {
                    "code": "INVALID_CREDENTIALS",
                    "message": "Invalid email or password"
                }
            }),
            401,
        )

    # 7) Check the password hash
    if not check_password_hash(user.password_hash, password):  # explanation - compare stored hash with entered password
        return (
            jsonify({
                "error": {
                    "code": "INVALID_CREDENTIALS",
                    "message": "Invalid email or password"
                }
            }),
            401,
        )

    # 8) At this point, email and password are correct
    # explanation - read JWT settings from configuration
    secret = current_app.config["JWT_SECRET_KEY"]
    lifetime_seconds = current_app.config["JWT_ACCESS_TOKEN_LIFETIME_SECONDS"]

    # explanation - compute expiry time in UTC
    now = dt.datetime.now(dt.timezone.utc)
    exp = now + dt.timedelta(seconds=lifetime_seconds)

    # explanation - build the JWT payload (claims)
    payload = {
        "sub": str(user.id),   # explanation - subject / identity, must be a string
        "role": "player",      # explanation - placeholder role for now
        "exp": exp,            # explanation - token expiry timestamp
    }

    # explanation - encode and sign the JWT using HS256
    token = jwt.encode(payload, secret, algorithm="HS256")

    # explanation - return the access token to the client
    return (
        jsonify({
            "access_token": token
        }),
        200,
    )

@auth_bp.route("/users/me", methods=["GET"])  # explanation - handle GET /auth/users/me
@require_auth  # explanation - only run if token was valid and g.user_id was set
def get_my_profile():
    user = User.query.get(g.user_id)  # explanation - load the user whose id came from the token

    if user is None:  # explanation - token ok but account no longer exists
        return (
            jsonify({
                "error": {
                    "code": "NOT_FOUND",
                    "message": "User not found"
                }
            }),
            404,
        )

    return (
        jsonify({
            "user": {
                "id": user.id,
                "email": user.email,
                "created_at": user.created_at.isoformat() if user.created_at else None,
            }
        }),
        200,
    )  

def require_auth(fn):
    @wraps(fn)  # explanation - keep original function name/docs for Flask
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")  # explanation - read Authorization header or "" if missing

        if not auth_header.startswith("Bearer "):  # explanation - if no Bearer token is provided
            return (
                jsonify({
                    "error": {
                        "code": "AUTH_REQUIRED",
                        "message": "Authorization: Bearer token required"
                    }
                }),
                401,
            )

        token = auth_header[len("Bearer "):].strip()  # explanation - remove "Bearer " prefix and extra spaces to get the raw JWT

        secret = current_app.config["JWT_SECRET_KEY"]  # explanation - get the secret used to sign tokens from config

        decoded = jwt.decode(token, secret, algorithms=["HS256"])  # explanation - verify the token and turn it into a Python dict of claims

        g.user_id = int(decoded["sub"])  # explanation - store the user id from the token as an integer for this request

        return fn(*args, **kwargs)  # explanation - auth passed, now run the real route