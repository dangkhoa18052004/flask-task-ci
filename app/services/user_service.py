from app.extensions import db
from app.models import User

def register_user(username, password):
    existing = User.query.filter_by(username=username).first()
    if existing:
        raise ValueError("Username already exists")

    user = User(username=username, password=password)
    db.session.add(user)
    db.session.commit()
    return user

def login_user(username, password):
    user = User.query.filter_by(username=username).first()
    if not user:
        raise ValueError("User not found")

    if user.password != password:
        raise ValueError("Wrong password")

    return user