# Task 01

Create a FastAPI-based application to manage a "Task Management System" with the following features:

## API Endpoints

- Create a Task: Accept title, description, and status fields (status can be pending, in-progress, or completed).
- Get All Tasks: Return a list of tasks with pagination (default: 10 tasks per page).
- Update a Task: Allow updating the title and status of a task by its ID.
- Delete a Task: Remove a task by its ID.

## Database

Use PostgreSQL to store tasks.
Create a table tasks with columns:

|id |(Primary Key, UUID)|
|:---|:---|
|title| (String, Required)|
|description |(String, Optional)|
|status |(Enum: pending, in-progress, completed)|
|created_at |(Timestamp, Default: Current Time)|
|updated_at |(Timestamp, Auto-Update on Modify)|

## Requirements

1. Write a FastAPI application that includes the above endpoints.
2. Use SQLAlchemy or any ORM for database interactions.
3. Write the database schema and migration script for PostgreSQL using Alembic.
4. Add proper exception handling and validation using Pydantic models.
5. Implement a health-check endpoint for database connectivity.

## Solution design

This backend is built with FastAPI, SQLAlchemy, and PostgreSQL, structured for clarity and separation of concerns.

- **Application layout**: 
  - `app/main.py`: creates the FastAPI app, mounts the task router, exposes a simple root message and a DB health-check endpoint.
  - `app/routers/task.py`: HTTP layer for task CRUD with pagination and robust exception handling.
  - `app/schema/task.py`: Pydantic models for request/response validation and serialization.
  - `app/models/task.py`: SQLAlchemy ORM model and enum for persistent storage.
  - `app/crud/task.py`: Database operations (create/read/update/delete) isolated from HTTP concerns.
  - `app/database.py`: Session/engine setup and dependency (`get_db`).

- **Data model**:
  - `tasks` table with `id` (UUID), `title`, `description`, `status` (enum: pending, in-progress, completed), `created_at`, `updated_at`.
  - SQLAlchemy model `Task` with `TaskStatus` enum mirrors the Pydantic `StatusEnum` for type-safe mapping.

- **API endpoints**:
  - `POST /tasks/create-task`: create a task. Validates `title` length and optional fields via Pydantic.
  - `GET /tasks/get-tasks`: list tasks with pagination using `page` and `per_page` query params.
  - `PUT /tasks/update-tasks/{task_id}`: update `title` and/or `status` by UUID.
  - `DELETE /tasks/delete-tasks/{task_id}`: delete by UUID.
  - `GET /health/db`: checks DB connectivity by executing `SELECT 1`.

- **Validation**:
  - Pydantic schemas enforce constraints (e.g., `title` min/max length, enum values for `status`).
  - Response models (`TaskResponse`) ensure consistent output shape using `from_attributes=True`.

- **Exception handling**:
  - Router catches database errors and returns meaningful HTTP status codes without leaking internals.
    - 404 when a task is not found.
    - 400 for integrity violations (e.g., invalid enum transitions/data).
    - 422 for malformed payloads/data errors.
    - 500 for unexpected database errors.
  - Write operations call `db.rollback()` on failures to keep transactions consistent.
  - Errors are logged with a module-level logger for observability.

- **Pagination**:
  - `GET /tasks/get-tasks` uses `page` (>=1) and `per_page` (1–100) to compute offset/limit and returns the current page of tasks ordered by `created_at DESC`.

- **Migrations**:
  - Alembic is configured; `alembic/versions/*` contains the tasks table migration to align DB schema with the ORM model.

- **Deployment/runtime**:
  - Designed to run with PostgreSQL (see `docker-compose.yml`). The app uses dependency-injected DB sessions per request.