from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from datetime import timedelta
from ..database import db
from ..auth import create_access_token, get_password_hash, verify_password

router = APIRouter(prefix="/users", tags=["Auth"])
users = db["users"]

# --- Define input model ---
class UserCredentials(BaseModel):
    username: str
    password: str


@router.post("/register")
def register_user(credentials: UserCredentials):
    username = credentials.username
    password = credentials.password

    if users.find_one({"username": username}):
        raise HTTPException(status_code=400, detail="Username already exists")

    hashed_pw = get_password_hash(password)
    users.insert_one({"username": username, "password": hashed_pw})
    return {"message": "User registered successfully"}

@router.post("/login")
def login_user(credentials: UserCredentials):
    username = credentials.username
    password = credentials.password

    user = users.find_one({"username": username})
    if not user or not verify_password(password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(
        data={"sub": username},
        expires_delta=timedelta(minutes=60)
    )
    return {"access_token": access_token, "token_type": "bearer"}