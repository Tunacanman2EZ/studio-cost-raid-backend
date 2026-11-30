from flask import Blueprint, jsonify, request, g  # explanation - tools for blueprints, JSON responses, reading request data, and current user context
from .auth_guard import require_auth             # explanation - decorator that enforces JWT auth and sets g.user_id
from .models import Team                         # explanation - import the Team DB model
from .extensions import db                       # explanation - shared SQLAlchemy db object

teams_bp = Blueprint("teams", __name__, url_prefix="/teams")
# explanation - define the "teams" blueprint; all its routes start with /teams

@teams_bp.route("/", methods=["POST"])           # explanation - POST /teams/ endpoint
@require_auth                                    # explanation - only authenticated users can call this
def create_team():
    data = request.get_json() or {}              # explanation - read JSON body safely (fallback to empty dict)
    name = data.get("name")                      # explanation - pull out the team name field
    if not name:                                 # explanation - if name is missing or empty...
        return (                                 # explanation - ...return a structured INVALID_TEAM 400 error
            jsonify({
                "error": {
                    "code": "INVALID_TEAM",
                    "message": "name is required",
                }
            }),
            400,
        )

    team = Team(
        name=name,
        raid_score=0,
        total_contribution=0,
        user_id=g.user_id,                       # explanation - ownership: attach team to the caller’s user_id
    )

    db.session.add(team)        # explanation - stage the new team in the current DB session
    db.session.commit()         # explanation - commit the transaction so it’s saved

    return (
        jsonify({                # explanation - respond with the created team’s fields
            "id": team.id,
            "name": team.name,
            "raid_score": team.raid_score,
            "total_contribution": team.total_contribution,
            "user_id": team.user_id,
        }),
        201,                     # explanation - 201 Created to signal successful creation
    )
    
@teams_bp.route("/", methods=["GET"])
@require_auth
def _teams():
    # explanation - read the raw "page" query string value, defaulting to "1" if missing
    page_raw = request.args.get("page", "1")
    # explanation - read the raw "per_page" query string value, defaulting to "20" if missing
    per_page_raw = request.args.get("per_page", "20")

    try:
        # explanation - convert page_raw to an integer
        page = int(page_raw)
        # explanation - convert per_page_raw to an integer
        per_page = int(per_page_raw)
    except ValueError:
        # explanation - if either conversion fails (like "abc"), return a 400 error
        return jsonify({
            "error": {
                "code": "INVALID_PAGINATION",
                "message": "page and per_page must be positive integers",
            }
        }), 400

    # explanation - reject zero or negative values even if they were numeric
    if page < 1 or per_page < 1:
        return jsonify({
            "error": {
                "code": "INVALID_PAGINATION",
                "message": "page and per_page must be positive integers",
            }
        }), 400

    # explanation - enforce a maximum page size so one request can't be too large
    if per_page > 50:
        return jsonify({
            "error": {
                "code": "INVALID_PAGINATION",
                "message": "per_page cannot be greater than 50",
            }
        }), 400

        # explanation - count how many teams this user has in total
    total = Team.query.filter_by(user_id=g.user_id).count()

    # explanation - calculate how many pages exist for this user
    pages = (total + per_page - 1) // per_page

    # explanation - calculate how many rows to skip based on the page
    offset = (page - 1) * per_page

    # explanation - fetch just one page of this user's teams, ordered by id
    teams = (
        Team.query
        .filter_by(user_id=g.user_id)
        .order_by(Team.id)
        .offset(offset)
        .limit(per_page)
        .all()
    )

    return jsonify({
        "items": [
            {
                "id": t.id,
                "name": t.name,
                "raid_score": t.raid_score,
                "total_contribution": t.total_contribution,
                "user_id": t.user_id,
            }
            for t in teams
        ],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }), 200
    
@teams_bp.route("/<int:team_id>", methods=["GET"])
@require_auth
def get_team(team_id):
    # explanation - ask the database for the Team whose id matches team_id
    team = Team.query.get(team_id)

    # explanation - if no team exists with this id, return a JSON 404 error
    if team is None:
        return jsonify({
            "error": {
                "code": "TEAM_NOT_FOUND",
                "message": "team not found",
            }
        }), 404
        
    # explanation - team exists, but if its owner doesn't match the logged-in user,
    # explanation - reject with a 403 Forbidden and do not reveal the team data
    if team.user_id != g.user_id:
        return jsonify({
            "error": {
                "code": "NOT_YOUR_TEAM",
                "message": "not your team",
            }
        }), 403
            
    # explanation - team exists and belongs to g.user_id, so return its full JSON
    return jsonify({
        "id": team.id,
        "name": team.name,
        "raid_score": team.raid_score,
        "total_contribution": team.total_contribution,
        "user_id": team.user_id,
    }), 200
    
    
@teams_bp.route("/<int:team_id>", methods=["PATCH"])
@require_auth
def update_team(team_id):
    data = request.get_json()  # explanation - read JSON body

    team = Team.query.get(team_id)  # explanation - find team by id

    if team is None:
        return jsonify({
            "error": {
                "code": "TEAM_NOT_FOUND",
                "message": "team not found",
            }
        }), 404

    if team.user_id != g.user_id:
        return jsonify({
            "error": {
                "code": "NOT_YOUR_TEAM",
                "message": "not your team",
            }
        }), 403

    # explanation - from here on, team exists and belongs to g.user_id
    if "name" in data:
        team.name = data["name"]

    db.session.commit()

    return jsonify({
        "id": team.id,
        "name": team.name,
        "raid_score": team.raid_score,
        "total_contribution": team.total_contribution,
        "user_id": team.user_id,
    }), 200
    
@teams_bp.route("/<int:team_id>", methods=["DELETE"])
@require_auth
def delete_team(team_id):
    team = Team.query.get(team_id)  # explanation - find team by id

    if team is None:
        return jsonify({"error": {"code": "TEAM_NOT_FOUND", "message": "team not found"}}), 404

    if team.user_id != g.user_id:
        return jsonify({"error": {"code": "NOT_YOUR_TEAM", "message": "not your team"}}), 403

    db.session.delete(team)   # explanation - mark the row for deletion
    db.session.commit()       # explanation - actually remove it
    return "", 204            # explanation - success, nothing to send back