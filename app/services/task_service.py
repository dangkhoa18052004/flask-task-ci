from __future__ import annotations

from datetime import date
from typing import Optional

from app.extensions import db
from app.models import Task


VALID_PRIORITIES = {"low", "medium", "high"}



def _normalize_priority(priority: Optional[str]) -> str:
    if priority is None or priority == "":
        return "medium"
    priority = priority.strip().lower()
    if priority not in VALID_PRIORITIES:
        raise ValueError("Invalid priority")
    return priority



def _parse_due_date(due_date: Optional[str | date]) -> Optional[date]:
    if due_date in (None, ""):
        return None
    if isinstance(due_date, date):
        return due_date
    try:
        return date.fromisoformat(due_date)
    except ValueError as exc:
        raise ValueError("Invalid due_date format. Use YYYY-MM-DD") from exc



def validate_task_input(
    title: Optional[str],
    description: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[str | date] = None,
    *,
    partial: bool = False,
) -> dict:
    payload: dict = {}

    if title is not None or not partial:
        cleaned_title = (title or "").strip()
        if not cleaned_title:
            raise ValueError("Title is required")
        if len(cleaned_title) > 100:
            raise ValueError("Title too long")
        payload["title"] = cleaned_title

    if description is not None or not partial:
        payload["description"] = (description or "").strip()

    if priority is not None or not partial:
        payload["priority"] = _normalize_priority(priority)

    if due_date is not None or not partial:
        payload["due_date"] = _parse_due_date(due_date)

    return payload



def create_task(
    title: str,
    description: str,
    owner_id: int,
    priority: Optional[str] = None,
    due_date: Optional[str | date] = None,
) -> Task:
    cleaned = validate_task_input(title, description, priority, due_date)

    existing = Task.query.filter_by(owner_id=owner_id, title=cleaned["title"]).first()
    if existing:
        raise ValueError("Duplicated title")

    task = Task(owner_id=owner_id, **cleaned)
    db.session.add(task)
    db.session.commit()
    return task



def list_tasks(
    owner_id: int,
    *,
    completed: Optional[bool] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
):
    query = Task.query.filter_by(owner_id=owner_id)

    if completed is not None:
        query = query.filter_by(completed=completed)

    if priority:
        query = query.filter_by(priority=_normalize_priority(priority))

    if search:
        query = query.filter(Task.title.ilike(f"%{search.strip()}%"))

    return query.order_by(Task.id.asc()).all()



def get_task(task_id: int, owner_id: Optional[int] = None) -> Task:
    task = Task.query.get(task_id)
    if not task:
        raise ValueError("Task not found")
    if owner_id is not None and task.owner_id != owner_id:
        raise PermissionError("Forbidden")
    return task



def update_task(
    task_id: int,
    user_id: int,
    *,
    title: Optional[str] = None,
    description: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[str | date] = None,
    completed: Optional[bool] = None,
) -> Task:
    task = get_task(task_id, user_id)
    cleaned = validate_task_input(
        title,
        description,
        priority,
        due_date,
        partial=True,
    )

    if "title" in cleaned:
        duplicate = (
            Task.query.filter_by(owner_id=user_id, title=cleaned["title"])
            .filter(Task.id != task.id)
            .first()
        )
        if duplicate:
            raise ValueError("Duplicated title")

    for key, value in cleaned.items():
        setattr(task, key, value)

    if completed is not None:
        task.completed = bool(completed)

    db.session.commit()
    return task



def complete_task(task_id: int, user_id: int) -> Task:
    task = get_task(task_id, user_id)
    task.completed = True
    db.session.commit()
    return task



def delete_task(task_id: int, user_id: int) -> bool:
    task = get_task(task_id, user_id)
    db.session.delete(task)
    db.session.commit()
    return True
