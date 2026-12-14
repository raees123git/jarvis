from fastapi import HTTPException
from app.database.mongodb import user_collection
import uuid


def register_user(user):
    if user_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="User already exists")

    user_id = str(uuid.uuid4())

    user_collection.insert_one({
        "user_id": user_id,
        "email": user.email,
        "password": user.password,
        "name": user.name,
    })

    return {"user_id": user_id, "user_name": user.name}

def login_user(user):
    matched_user = None
    with user_collection.find({"name": user.name}) as candidates:
        for candidate in candidates:
            if candidate["password"] != user.password:
                continue
            if matched_user is not None:
                raise HTTPException(status_code=401, detail="Invalid name or password")
            matched_user = candidate

    if matched_user is None:
        raise HTTPException(status_code=401, detail="Invalid name or password")

    return {"user_id": matched_user["user_id"], "user_name": matched_user["name"]}
