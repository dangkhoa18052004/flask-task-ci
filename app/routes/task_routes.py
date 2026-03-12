from flask import Blueprint, request, jsonify
from app.models import Task
from app.services.task_service import create_task, get_task, update_task, complete_task, delete_task

task_bp = Blueprint("task", __name__)

CURRENT_USER_ID = 1

@task_bp.route("/tasks", methods=["POST"])
def add_task():
    data = request.get_json()
    title = data.get("title", "").strip()
    description = data.get("description", "").strip()

    if not title:
        return jsonify({"error": "Title is required"}), 400

    if len(title) > 100:
        return jsonify({"error": "Title too long"}), 400

    try:
        task = create_task(title, description, CURRENT_USER_ID)
        return jsonify({
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "owner_id": task.owner_id
        }), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@task_bp.route("/tasks", methods=["GET"])
def list_tasks():
    tasks = Task.query.filter_by(owner_id=CURRENT_USER_ID).all()
    return jsonify([
        {
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "completed": t.completed,
            "owner_id": t.owner_id
        } for t in tasks
    ]), 200

@task_bp.route("/tasks/<int:task_id>", methods=["GET"])
def get_task_detail(task_id):
    try:
        task = get_task(task_id)
        return jsonify({
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "owner_id": task.owner_id
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404

@task_bp.route("/tasks/<int:task_id>", methods=["PUT"])
def edit_task(task_id):
    data = request.get_json()
    title = data.get("title", "").strip()
    description = data.get("description", "").strip()

    try:
        task = update_task(task_id, title, description, CURRENT_USER_ID)
        return jsonify({
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "owner_id": task.owner_id
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403

@task_bp.route("/tasks/<int:task_id>/complete", methods=["PATCH"])
def mark_complete(task_id):
    try:
        task = complete_task(task_id, CURRENT_USER_ID)
        return jsonify({
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "owner_id": task.owner_id
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403

@task_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
def remove_task(task_id):
    try:
        delete_task(task_id, CURRENT_USER_ID)
        return jsonify({"message": "Deleted successfully"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403