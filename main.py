import sqlite3
from pathlib import Path
from contextlib import closing

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB = Path(__file__).with_name("users.db")
app = FastAPI()

class UserCreate(BaseModel):
    username: str
    email: str

class User(UserCreate):
    id: int

def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with closing(connect()) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    email TEXT NOT NULL
                )
            """)
            if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
                conn.executemany(
                    "INSERT INTO users (username, email) VALUES (?, ?)",
                    [("anna", "anna@example.com"), ("oleh", "oleh@example.com")]
                )

init_db()

@app.get("/users", response_model=list[User])
def get_users():
    with closing(connect()) as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM users ORDER BY id")]

@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    with closing(connect()) as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "User not found")
        return dict(row)

@app.post("/create_user", response_model=User, status_code=201)
def create_user(data: UserCreate):
    with closing(connect()) as conn:
        with conn:
            cursor = conn.execute(
                "INSERT INTO users (username, email) VALUES (?, ?)",
                (data.username, data.email)
            )
            return dict(id=cursor.lastrowid, **data.model_dump())
