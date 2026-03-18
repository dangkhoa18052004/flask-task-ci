from flask import Blueprint, g, jsonify, request

from app.services.task_service import (
    complete_task,
    create_task,
    delete_task,
    get_task,
    list_tasks,
    update_task,
)
from app.utils.auth import auth_required


task_bp = Blueprint("task", __name__)



def serialize_task(task):
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "priority": task.priority,
        "completed": task.completed,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "owner_id": task.owner_id,
        "created_at": task.created_at.isoformat(),
    }



def parse_bool(value):
    if value is None:
        return None
    lowered = value.strip().lower()
    if lowered in {"true", "1", "yes"}:
        return True
    if lowered in {"false", "0", "no"}:
        return False
    raise ValueError("Invalid completed filter")


@task_bp.route("/tasks", methods=["POST"])
@auth_required
def add_task():
    data = request.get_json(silent=True) or {}

    try:
        task = create_task(
            data.get("title", ""),
            data.get("description", ""),
            g.current_user.id,
            data.get("priority"),
            data.get("due_date"),
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify(serialize_task(task)), 201


@task_bp.route("/tasks", methods=["GET"])
@auth_required
def get_tasks():
    try:
        completed = parse_bool(request.args.get("completed"))
        tasks = list_tasks(
            g.current_user.id,
            completed=completed,
            priority=request.args.get("priority"),
            search=request.args.get("search"),
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify([serialize_task(task) for task in tasks]), 200


@task_bp.route("/tasks/<int:task_id>", methods=["GET"])
@auth_required
def get_task_detail(task_id: int):
    try:
        task = get_task(task_id, g.current_user.id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404
    except PermissionError as exc:
        return jsonify({"error": str(exc)}), 403

    return jsonify(serialize_task(task)), 200


@task_bp.route("/tasks/<int:task_id>", methods=["PUT"])
@auth_required
def edit_task(task_id: int):
    data = request.get_json(silent=True) or {}

    try:
        task = update_task(
            task_id,
            g.current_user.id,
            title=data.get("title"),
            description=data.get("description"),
            priority=data.get("priority"),
            due_date=data.get("due_date"),
            completed=data.get("completed"),
        )
    except ValueError as exc:
        message = str(exc)
        status_code = 404 if message == "Task not found" else 400
        return jsonify({"error": message}), status_code
    except PermissionError as exc:
        return jsonify({"error": str(exc)}), 403

    return jsonify(serialize_task(task)), 200


@task_bp.route("/tasks/<int:task_id>/complete", methods=["PATCH"])
@auth_required
def mark_complete(task_id: int):
    try:
        task = complete_task(task_id, g.current_user.id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404
    except PermissionError as exc:
        return jsonify({"error": str(exc)}), 403

    return jsonify(serialize_task(task)), 200


@task_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
@auth_required
def remove_task(task_id: int):
    try:
        delete_task(task_id, g.current_user.id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404
    except PermissionError as exc:
        return jsonify({"error": str(exc)}), 403

    return jsonify({"message": "Deleted successfully"}), 200
