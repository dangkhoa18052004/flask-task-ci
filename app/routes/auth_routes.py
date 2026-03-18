from flask import Blueprint, jsonify, request

from app.services.user_service import login_user, register_user
from app.utils.auth import generate_token


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    try:
        user = register_user(
            data.get("username", ""),
            data.get("password", ""),
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"id": user.id, "username": user.username}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    try:
        user = login_user(
            data.get("username", ""),
            data.get("password", ""),
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 401

    return (
        jsonify(
            {
                "message": "Login successful",
                "token": generate_token(user.id),
                "user": {"id": user.id, "username": user.username},
            }
        ),
        200,
    )
