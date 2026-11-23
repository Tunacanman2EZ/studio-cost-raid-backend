from flask import Blueprint, jsonify, g   # explanation - Blueprint for routes, jsonify for JSON responses, g to read the id require_auth stored
from .auth_guard import require_auth       # explanation - the decorator that checks the Bearer token before this route runs
from .models import User                   # explanation - your real User model

# explanation - url_prefix="/auth" so the final route is GET /auth/users/me, matching both
# the tutor's suggested exercise and what test_profile.py already calls.
users_bp = Blueprint("users", __name__, url_prefix="/auth")


@users_bp.route("/users/me", methods=["GET"])
@require_auth  # explanation - require_auth runs first; if the token is missing/invalid/expired, this view never runs at all
def get_me():
    # explanation - require_auth already decoded the token and stored the user id in g.user_id.
    # We trust THAT id, never a user id from the URL or request body - otherwise anyone could
    # pass someone else's id and read their profile.
    user = User.query.get(g.user_id)

    if user is None:
        # explanation - the token was valid, but the user it points to no longer exists
        # (e.g. the account was deleted after the token was issued).
        return (
            jsonify({
                "error": {
                    "code": "USER_NOT_FOUND",
                    "message": "User not found",
                }
            }),
            404,
        )

    # explanation - return ONLY safe, public fields - password_hash never leaves this function.
    return (
        jsonify({
            "id": user.id,
            "email": user.email,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        }),
        200,
    )
