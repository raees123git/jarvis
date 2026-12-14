from fastapi import APIRouter
from pydantic import BaseModel
from app.services.user_service import register_user, login_user

user_router = APIRouter()


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    name: str
    password: str


@user_router.post("/signup")
def sign_up(user: RegisterRequest):
    return register_user(user)


@user_router.post("/login")
def login(user: LoginRequest):
    return login_user(user)
