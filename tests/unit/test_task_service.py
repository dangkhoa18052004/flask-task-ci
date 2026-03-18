from datetime import date

import pytest

from app.models import Task
from app.services.task_service import (
    complete_task,
    create_task,
    delete_task,
    get_task,
    list_tasks,
    update_task,
)
from app.services.user_service import register_user



def test_create_task_success(app):
    with app.app_context():
        user = register_user("alice", "123456")
        task = create_task("Task A", "demo", user.id, "high", "2030-01-01")
        assert task.title == "Task A"
        assert task.priority == "high"
        assert task.due_date.isoformat() == "2030-01-01"



def test_create_task_duplicate(app):
    with app.app_context():
        user = register_user("alice", "123456")
        create_task("Task A", "demo", user.id)
        with pytest.raises(ValueError, match="Duplicated title"):
            create_task("Task A", "demo2", user.id)



def test_create_task_invalid_priority(app):
    with app.app_context():
        user = register_user("alice", "123456")
        with pytest.raises(ValueError, match="Invalid priority"):
            create_task("Task A", "demo", user.id, "urgent")



def test_create_task_invalid_due_date(app):
    with app.app_context():
        user = register_user("alice", "123456")
        with pytest.raises(ValueError, match="Invalid due_date format"):
            create_task("Task A", "demo", user.id, "high", "2030/01/01")



def test_get_task_success(app):
    with app.app_context():
        user = register_user("alice", "123456")
        task = create_task("Task A", "demo", user.id)
        loaded = get_task(task.id, user.id)
        assert loaded.id == task.id



def test_get_task_forbidden(app):
    with app.app_context():
        user1 = register_user("alice", "123456")
        user2 = register_user("bob", "123456")
        task = create_task("Task A", "demo", user1.id)
        with pytest.raises(PermissionError, match="Forbidden"):
            get_task(task.id, user2.id)



def test_update_task_success(app):
    with app.app_context():
        user = register_user("alice", "123456")
        task = create_task("Task A", "demo", user.id)
        updated = update_task(
            task.id,
            user.id,
            title="Task B",
            description="new desc",
            priority="low",
            due_date="2030-02-01",
            completed=True,
        )
        assert updated.title == "Task B"
        assert updated.description == "new desc"
        assert updated.priority == "low"
        assert updated.completed is True
        assert updated.due_date == date(2030, 2, 1)



def test_update_task_forbidden(app):
    with app.app_context():
        user1 = register_user("alice", "123456")
        user2 = register_user("bob", "123456")
        task = create_task("Task A", "demo", user1.id)
        with pytest.raises(PermissionError, match="Forbidden"):
            update_task(task.id, user2.id, title="New title")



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
        assert Task.query.get(task.id) is None



def test_list_tasks_with_filters(app):
    with app.app_context():
        user = register_user("alice", "123456")
        task1 = create_task("Write report", "demo", user.id, "high")
        task2 = create_task("Buy food", "demo", user.id, "low")
        complete_task(task1.id, user.id)

        completed_tasks = list_tasks(user.id, completed=True)
        low_tasks = list_tasks(user.id, priority="low")
        searched_tasks = list_tasks(user.id, search="report")

        assert [task.id for task in completed_tasks] == [task1.id]
        assert [task.id for task in low_tasks] == [task2.id]
        assert [task.id for task in searched_tasks] == [task1.id]
