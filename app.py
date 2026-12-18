import os
from contextlib import closing

import pyodbc
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# Fetch the connection string from the environment variable.
connection_string = os.environ.get("CONNECTION_STRING")

# Never print the connection string because it may contain credentials.
if connection_string:
    print("Connection string configured.")
else:
    print("Connection string not found in environment variables.")


app = FastAPI()

# Development configuration; review allowed origins before production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Task(BaseModel):
    title: str
    description: str


# Existing demo response; this endpoint does not check the database.
@app.get("/")
def root():
    return [
        {"id": 1, "title": "Task 1", "description": "Test task"},
        {"id": 2, "title": "Task 2", "description": "Demo task"},
    ]


# List all tasks from SQL.
@app.get("/tasks")
def list_tasks():
    if not connection_string:
        raise HTTPException(
            status_code=503,
            detail="Database connection not configured",
        )

    try:
        with closing(pyodbc.connect(connection_string)) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT ID, Title, Description FROM Tasks")
            rows = cursor.fetchall()

        return [
            {"ID": row[0], "Title": row[1], "Description": row[2]}
            for row in rows
        ]
    except pyodbc.Error:
        raise HTTPException(
            status_code=500,
            detail="Database query failed",
        ) from None


# Retrieve a single task by ID from SQL.
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    if not connection_string:
        raise HTTPException(
            status_code=503,
            detail="Database connection not configured",
        )

    try:
        with closing(pyodbc.connect(connection_string)) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT ID, Title, Description FROM Tasks WHERE ID = ?",
                task_id,
            )
            row = cursor.fetchone()
    except pyodbc.Error:
        raise HTTPException(
            status_code=500,
            detail="Database query failed",
        ) from None

    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"ID": row[0], "Title": row[1], "Description": row[2]}
