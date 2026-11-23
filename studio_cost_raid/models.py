import datetime as dt  # explanation - needed for the created_at default below

from .extensions import db

class User(db.Model):  # explanation - define the User model using SQLAlchemy's base class
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False, default="user")  # explanation - store the user's role, defaulting to "user" so every user has a role
    # explanation - default runs at insert time and fills this in automatically, so every
    # new user gets a real timestamp instead of staying None forever.
    created_at = db.Column(db.DateTime, default=lambda: dt.datetime.now(dt.timezone.utc))