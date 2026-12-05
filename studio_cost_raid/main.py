from flask import Blueprint, jsonify              # explanation - tools for defining blueprints and sending JSON
from .auth_guard import require_auth              # explanation - reuse your auth decorator

main_bp = Blueprint('main', __name__)            # explanation - "main" blueprint, no url_prefix, so routes are at root

@main_bp.route("/protected-test", methods=["GET"])  # explanation - GET /protected-test
@require_auth                                      # explanation - must be authenticated
def protected_test():
    return {"message": "You reached the protected route"}  # explanation - simple JSON test of auth

@main_bp.route("/health", methods=["GET"])        # explanation - GET /health
def health():                                     # explanation - health check endpoint
    return jsonify({"status": "ok"}), 200         # explanation - status JSON for uptime probes / tests