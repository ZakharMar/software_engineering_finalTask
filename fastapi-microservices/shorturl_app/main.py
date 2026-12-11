import os
import sqlite3
import secrets

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

app = FastAPI(title="Short URL Service", version="1.0.0")

DB_PATH = os.getenv("DB_PATH", "shorturl.db")

# Модель входящих данных
class URLCreate(BaseModel):
    url: HttpUrl


# Подключение к SQLite
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Создание таблицы при запуске
@app.on_event("startup")
def startup():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_id TEXT UNIQUE NOT NULL,
                full_url TEXT NOT NULL
            )
        """)


# POST /shorten — создание короткой ссылки
@app.post("/shorten", status_code=201)
def shorten_url(data: URLCreate):
    full_url = str(data.url)

    with get_db() as conn:
        while True:
            short_id = secrets.token_urlsafe(5)

            existing = conn.execute(
                "SELECT id FROM urls WHERE short_id = ?",
                (short_id,)
            ).fetchone()

            if existing is None:
                break

        conn.execute(
            "INSERT INTO urls (short_id, full_url) VALUES (?, ?)",
            (short_id, full_url)
        )

    return {
        "short_id": short_id,
        "short_url": f"http://localhost:8001/{short_id}",
        "full_url": full_url
    }


# GET /{short_id} — перенаправление
@app.get("/{short_id}")
def redirect_url(short_id: str):
    with get_db() as conn:
        row = conn.execute(
            "SELECT full_url FROM urls WHERE short_id = ?",
            (short_id,)
        ).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="URL not found")

    return RedirectResponse(url=row["full_url"], status_code=307)


# GET /stats/{short_id} — информация о ссылке
@app.get("/stats/{short_id}")
def get_stats(short_id: str):
    with get_db() as conn:
        row = conn.execute(
            "SELECT short_id, full_url FROM urls WHERE short_id = ?",
            (short_id,)
        ).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="URL not found")

    return {
        "short_id": row["short_id"],
        "full_url": row["full_url"],
        "short_url": f"http://localhost:8001/{short_id}"
    }
