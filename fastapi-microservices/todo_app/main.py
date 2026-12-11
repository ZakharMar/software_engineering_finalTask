import os
import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="ToDo Service", version="1.0.0")

DB_PATH = os.getenv("DB_PATH", "todo.db")

# Модели данных
class ItemCreate(BaseModel):
    title: str
    description: str | None = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: str
    description: str | None = None
    completed: bool = False


# Подключение к базе данных
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Создание таблицы при запуске приложения
@app.on_event("startup")
def startup():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN NOT NULL DEFAULT 0
            )
        """)


# POST /items — создание задачи
@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO items (title, description, completed)
            VALUES (?, ?, ?)
            """,
            (item.title, item.description, item.completed)
        )

        item_id = cursor.lastrowid

        row = conn.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()

        return dict(row)


# GET /items — получение всех задач
@app.get("/items")
def get_items():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM items").fetchall()
        return [dict(row) for row in rows]


# GET /items/{item_id} — получение задачи по ID
@app.get("/items/{item_id}")
def get_item(item_id: int):
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Item not found")

        return dict(row)


# PUT /items/{item_id} — обновление задачи
@app.put("/items/{item_id}")
def update_item(item_id: int, item: ItemUpdate):
    with get_db() as conn:
        cursor = conn.execute(
            """
            UPDATE items
            SET title = ?, description = ?, completed = ?
            WHERE id = ?
            """,
            (item.title, item.description, item.completed, item_id)
        )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Item not found")

        row = conn.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()

        return dict(row)


# DELETE /items/{item_id} — удаление задачи
@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    with get_db() as conn:
        cursor = conn.execute(
            "DELETE FROM items WHERE id = ?", (item_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Item not found")

        return {"message": "Item deleted successfully"}
