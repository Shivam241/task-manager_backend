from typing import List
from uuid import UUID
import logging
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, DataError, SQLAlchemyError

from app.database import get_db
from app.crud import task as taskCrud
from app.schema import task as taskSchema

router = APIRouter(
    prefix="/tasks", 
    tags=["Tasks"]
)

logger = logging.getLogger(__name__)

@router.post("/create-task", response_model=taskSchema.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task_in: taskSchema.TaskCreate, db: Session = Depends(get_db)):
    try:
        task = taskCrud.create_task(db, task_in)
        return task
    except IntegrityError:
        db.rollback()
        logger.exception("Integrity error while creating task")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid task data")
    except DataError:
        db.rollback()
        logger.exception("Data error while creating task")
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Malformed task data")
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while creating task")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error")



@router.get("/get-tasks", response_model=List[taskSchema.TaskResponse])
def read_tasks(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    try:
        offset = (page - 1) * per_page
        tasks = taskCrud.get_tasks(db, offset=offset, limit=per_page)
        return tasks
    except SQLAlchemyError:
        logger.exception("Database error while reading tasks")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error")



@router.put("/update-task/{task_id}", response_model=taskSchema.TaskResponse)
def update_task(task_id: UUID, updates: taskSchema.TaskUpdate, db: Session = Depends(get_db)):
    task = taskCrud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    try:
        updated = taskCrud.update_task(db, task, updates)
        return updated
    except IntegrityError:
        db.rollback()
        logger.exception("Integrity error while updating task %s", task_id)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid update data")
    except DataError:
        db.rollback()
        logger.exception("Data error while updating task %s", task_id)
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Malformed update data")
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while updating task %s", task_id)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error")



@router.delete("/delete-task/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: UUID, db: Session = Depends(get_db)):
    task = taskCrud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    try:
        taskCrud.delete_task(db, task)
        return None
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while deleting task %s", task_id)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error")