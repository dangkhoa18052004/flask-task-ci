import pytest
from app.services.user_service import register_user
from app.services.task_service import create_task, update_task, complete_task, delete_task

def test_create_task_success(app):
    with app.app_context():
        user = register_user("alice", "123456")
        task = create_task("Task A", "demo", user.id)
        assert task.title == "Task A"

def test_create_task_duplicate(app):
    with app.app_context():
        user = register_user("alice", "123456")
        create_task("Task A", "demo", user.id)
        with pytest.raises(ValueError, match="Duplicated title"):
            create_task("Task A", "demo2", user.id)

def test_update_task_forbidden(app):
    with app.app_context():
        user1 = register_user("alice", "123456")
        user2 = register_user("bob", "123456")
        task = create_task("Task A", "demo", user1.id)
        with pytest.raises(PermissionError, match="Forbidden"):
            update_task(task.id, "New title", "new desc", user2.id)

def test_complete_task_not_found(app):
    with app.app_context():
        user = register_user("alice", "123456")
        with pytest.raises(ValueError, match="Task not found"):
            complete_task(999, user.id)

def test_delete_task_success(app):
    with app.app_context():
        user = register_user("alice", "123456")
        task = create_task("Task A", "demo", user.id)
        assert delete_task(task.id, user.id) is True