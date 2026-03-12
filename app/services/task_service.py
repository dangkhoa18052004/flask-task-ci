from app.extensions import db
from app.models import Task

def create_task(title, description, owner_id):
    existing = Task.query.filter_by(owner_id=owner_id, title=title).first()
    if existing:
        raise ValueError("Duplicated title")

    task = Task(title=title, description=description, owner_id=owner_id)
    db.session.add(task)
    db.session.commit()
    return task

def get_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        raise ValueError("Task not found")
    return task

def update_task(task_id, title, description, user_id):
    task = Task.query.get(task_id)
    if not task:
        raise ValueError("Task not found")

    if task.owner_id != user_id:
        raise PermissionError("Forbidden")

    task.title = title
    task.description = description
    db.session.commit()
    return task

def complete_task(task_id, user_id):
    task = Task.query.get(task_id)
    if not task:
        raise ValueError("Task not found")

    if task.owner_id != user_id:
        raise PermissionError("Forbidden")

    task.completed = True
    db.session.commit()
    return task

def delete_task(task_id, user_id):
    task = Task.query.get(task_id)
    if not task:
        raise ValueError("Task not found")

    if task.owner_id != user_id:
        raise PermissionError("Forbidden")

    db.session.delete(task)
    db.session.commit()
    return True