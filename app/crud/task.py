from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.models import task as taskModel
from app.schema import task as taskSchema


def create_task(db: Session, task_in: taskSchema.TaskCreate) -> taskModel.Task:
    task = taskModel.Task(
        title=task_in.title,
        description=task_in.description,
        status=taskModel.TaskStatus(task_in.status.value)
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task(db: Session, task_id: UUID) -> Optional[taskModel.Task]:
    return db.query(taskModel.Task).filter(taskModel.Task.id == task_id).first()


def get_tasks(db: Session, offset: int = 0, limit: int = 10) -> List[taskModel.Task]:
    return db.query(taskModel.Task).order_by(taskModel.Task.created_at.desc()).offset(offset).limit(limit).all()


def update_task(db: Session, task: taskModel.Task, updates: taskSchema.TaskUpdate) -> taskModel.Task:
    if updates.title is not None:
        task.title = updates.title
    if updates.status is not None:
        task.status = taskModel.TaskStatus(updates.status.value)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: taskModel.Task) -> None:
    db.delete(task)
    db.commit()