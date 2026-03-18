from app.extensions import db
from app.models import User


MIN_PASSWORD_LENGTH = 6



def validate_credentials(username: str, password: str) -> tuple[str, str]:
    cleaned_username = username.strip()
    if not cleaned_username:
        raise ValueError("Username is required")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
    return cleaned_username, password



def register_user(username: str, password: str) -> User:
    cleaned_username, password = validate_credentials(username, password)

    existing = User.query.filter_by(username=cleaned_username).first()
    if existing:
        raise ValueError("Username already exists")

    user = User(username=cleaned_username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user



def login_user(username: str, password: str) -> User:
    cleaned_username = username.strip()
    if not cleaned_username:
        raise ValueError("Username is required")
    if not password:
        raise ValueError("Password is required")

    user = User.query.filter_by(username=cleaned_username).first()
    if not user:
        raise ValueError("User not found")
    if not user.check_password(password):
        raise ValueError("Wrong password")
    return user
from app.extensions import db
from app.models import User


MIN_PASSWORD_LENGTH = 6



def validate_credentials(username: str, password: str) -> tuple[str, str]:
    cleaned_username = username.strip()
    if not cleaned_username:
        raise ValueError("Username is required")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
    return cleaned_username, password



def register_user(username: str, password: str) -> User:
    cleaned_username, password = validate_credentials(username, password)

    existing = User.query.filter_by(username=cleaned_username).first()
    if existing:
        raise ValueError("Username already exists")

    user = User(username=cleaned_username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user



def login_user(username: str, password: str) -> User:
    cleaned_username = username.strip()
    if not cleaned_username:
        raise ValueError("Username is required")
    if not password:
        raise ValueError("Password is required")

    user = User.query.filter_by(username=cleaned_username).first()
    if not user:
        raise ValueError("User not found")
    if not user.check_password(password):
        raise ValueError("Wrong password")
    return user
