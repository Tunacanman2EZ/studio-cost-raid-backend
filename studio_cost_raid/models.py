import datetime as dt  # explanation - needed for the created_at default below

from .extensions import db

class User(db.Model):  # explanation - define the User model using SQLAlchemy's base class
    __tablename__ = "user"  # explanation - explicit table name so migrations & foreign keys are stable

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False, default="user")
    created_at = db.Column(db.DateTime, default=lambda: dt.datetime.now(dt.timezone.utc))
    teams = db.relationship("Team", back_populates="owner")  # explanation - one user can own many teams
    
class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), unique=True, nullable=False)
    raid_score = db.Column(db.Float, nullable=False, default=0)
    total_contribution = db.Column(db.Float, nullable=False, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)  # explanation - FK to the owning user row
    owner = db.relationship("User", back_populates="teams")  # explanation - this team belongs to a single user