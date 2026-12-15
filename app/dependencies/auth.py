import os
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError

load_dotenv()

SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ALGORITHM = "HS256"
ISSUER = "jarvis"
AUDIENCE = "jarvis-api"
ACCESS_TOKEN_SECONDS = 30 * 60

if len(SECRET_KEY.encode("utf-8")) < 32:
    raise RuntimeError("JWT_SECRET_KEY must contain at least 32 bytes")

bearer = HTTPBearer(bearerFormat="JWT", auto_error=False)


def create_access_token(user_id: str) -> str:
    now = datetime.now(timezone.utc)

    return jwt.encode(
        {
            "sub": user_id,
            "iss": ISSUER,
            "aud": AUDIENCE,
            "iat": now,
            "exp": now + timedelta(seconds=ACCESS_TOKEN_SECONDS),
        },
        SECRET_KEY,
        algorithm=ALGORITHM,
    )


def get_current_user_id(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer),
    ],
) -> str:
    unauthorized = HTTPException(
        status_code=401,
        detail="Missing, invalid, or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        claims = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={"require": ["sub", "iss", "aud", "iat", "exp"]},
        )
    except InvalidTokenError as exc:
        raise unauthorized from exc

    user_id = claims["sub"]
    if not isinstance(user_id, str) or not user_id:
        raise unauthorized

    return user_id


CurrentUserId = Annotated[str, Depends(get_current_user_id)]