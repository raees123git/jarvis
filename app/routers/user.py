from fastapi import APIRouter
from pydantic import BaseModel
from app.services.user_service import register_user, login_user
from app.dependencies.auth import ACCESS_TOKEN_SECONDS, create_access_token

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
    account = login_user(user)

    return {
        **account,
        "access_token": create_access_token(account["user_id"]),
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_SECONDS,
    }
