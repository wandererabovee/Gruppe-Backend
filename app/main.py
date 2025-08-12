import os
from fastapi import FastAPI, HTTPException, Depends, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List, Optional

CORS_ALLOWED_ORIGINS = [o.strip() for o in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:5173").split(",")]

app = FastAPI(title="German API (wire-up POC)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOWED_ORIGINS,
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

USERS: dict[str, dict] = {}
NEXT_ID = 1

def make_token(user_id: int) -> str:
    return f"fake.{user_id}"

def get_current_user(authorization: str | None = Header(None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "Missing token")
    token = authorization.split(" ", 1)[1]
    if not token.startswith("fake."):
        raise HTTPException(401, "Bad token")
    try:
        uid = int(token.split(".", 1)[1])
    except ValueError:
        raise HTTPException(401, "Bad token")
    for u in USERS.values():
        if u["id"] == uid:
            return u
    raise HTTPException(401, "User not found")

class AuthIn(BaseModel):
    email: EmailStr
    password: str

class SubmitItem(BaseModel):
    item_id: int
    grade: int
    took_ms: Optional[int] = None

@app.get("/health")
def health(): return {"ok": True}

@app.post("/auth/register")
def register(body: AuthIn):
    global NEXT_ID
    if body.email in USERS:
        raise HTTPException(400, "Email already registered")
    user = {"id": NEXT_ID, "email": body.email, "password": body.password}
    USERS[body.email] = user
    NEXT_ID += 1
    return {"user_id": user["id"], "access_token": make_token(user["id"])}

@app.post("/auth/login")
def login(body: AuthIn):
    user = USERS.get(body.email)
    if not user or user["password"] != body.password:
        raise HTTPException(401, "Invalid credentials")
    return {"user_id": user["id"], "access_token": make_token(user["id"])}

@app.get("/reader/text")
def reader_text(user = Depends(get_current_user)):
    return {"text_id": 0, "title": "Coming soon", "level": "A1",
            "content_tokens": [], "tokens": []}

@app.get("/reviews/queue")
def reviews_queue(limit: int = 10, seed_from: Optional[str] = Query(None), user = Depends(get_current_user)):
    return {"items": []}

@app.post("/reviews/submit")
def reviews_submit(items: List[SubmitItem], user = Depends(get_current_user)):
    return {"results": []}

@app.get("/stats/summary")
def stats_summary(user = Depends(get_current_user)):
    return {"today_answered": 0, "streak": 0, "due_tomorrow": 0}
