from functools import wraps
from typing import Optional

from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.extensions import db
from app.models import User


class AuthError(ValueError):
    pass


def _serializer() -> URLSafeTimedSerializer:
    secret_key = current_app.config.get("SECRET_KEY") or "dev-secret-key"
    return URLSafeTimedSerializer(secret_key)


def generate_token(user_id: int) -> str:
    return _serializer().dumps({"user_id": user_id})


def verify_token(token: str) -> User:
    try:
        payload = _serializer().loads(
            token,
            max_age=current_app.config.get("TOKEN_MAX_AGE", 86400),
        )
    except SignatureExpired as exc:
        raise AuthError("Token expired") from exc
    except BadSignature as exc:
        raise AuthError("Invalid token") from exc

    user = db.session.get(User, payload.get("user_id"))
    if not user:
        raise AuthError("User not found")
    return user


def get_current_user() -> Optional[User]:
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None

    token = auth_header.split(" ", 1)[1].strip()
    if not token:
        return None

    return verify_token(token)


def auth_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        try:
            user = get_current_user()
        except AuthError as exc:
            return jsonify({"error": str(exc)}), 401

        if user is None:
            return jsonify({"error": "Authentication required"}), 401

        g.current_user = user
        return view_func(*args, **kwargs)

    return wrapper