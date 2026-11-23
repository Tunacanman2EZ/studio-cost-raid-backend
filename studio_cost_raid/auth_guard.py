import functools
import jwt  # explanation - library to decode and verify JWT tokens

from flask import (
    request,      # explanation - read headers from the incoming request
    jsonify,      # explanation - send JSON responses
    g,            # explanation - per-request storage (we'll use for user_id)
    current_app,  # explanation - access app config like JWT_SECRET_KEY
)


def require_auth(view_func):
    # define a function that TAKES another function (your route) as input

    @functools.wraps(view_func)
    # this makes the wrapper keep the original function's name/docs (helps Flask & debugging)
    def wrapper(*args, **kwargs):
        # this is the new function that will actually run when the route is called

        auth_header = request.headers.get("Authorization", "")  # read Authorization header or "" if missing

        if not auth_header.startswith("Bearer "):  # if header is missing or doesn't start with 'Bearer '
            response_body = {                      # build JSON error body
                "error": {
                    "code": "AUTH_REQUIRED",
                    "message": "Authorization Bearer token required",
                }
            }
            return jsonify(response_body), 401     # stop here and return HTTP 401

        token = auth_header.removeprefix("Bearer ").strip()  # cut off 'Bearer ' and spaces; header is OK here

        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"],
            )  # verify signature & exp, get payload dict

            g.user_id = int(payload["sub"])  # store current user id for this request

        except jwt.ExpiredSignatureError:
            error_body = {
                "error": {
                    "code": "TOKEN_EXPIRED",
                    "message": "Token has expired",
                }
            }
            return jsonify(error_body), 401

        except jwt.PyJWTError:
            error_body = {
                "error": {
                    "code": "INVALID_TOKEN",
                    "message": "Invalid token",
                }
            }
            return jsonify(error_body), 401

        # explanation - token checked out and g.user_id is set, so actually run the real route now.
        # Without this line, the decorator silently returns None on the SUCCESS path, and Flask
        # crashes with "'NoneType' object is not callable" the moment a valid token hits the route.
        return view_func(*args, **kwargs)

    # explanation - give back the wrapper we just built; without this, require_auth itself
    # returns None, so @require_auth would replace your route with None instead of protecting it.
    return wrapper