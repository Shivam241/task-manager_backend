import fastapi
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import Depends

from app.database import get_db
from app.routers import router as task_router

app = fastapi.FastAPI()

app.include_router(task_router)

app.get("/")(lambda: {"message": "Welcome to the Task Manager API"})

@app.get("/health/db")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        return {"status": "error", "details": str(e)}