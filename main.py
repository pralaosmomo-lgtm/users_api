from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class UserCreate(BaseModel):
    username: str
    email: str

class User(UserCreate):
    id: int

users = [
    User(id=1, username="anna", email="anna@example.com"),
    User(id=2, username="oleh", email="oleh@example.com"),
]

@app.get("/users", response_model=list[User])
def get_users():
    return users

@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    for user in users:
        if user.id == user_id:
            return user
    raise HTTPException(404, "User not found")

@app.post("/create_user", response_model=User, status_code=201)
def create_user(data: UserCreate):
    user = User(id=max((u.id for u in users), default=0) + 1, **data.model_dump())
    users.append(user)
    return user
