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

    print(f"Registered new user: {user.name} ({user_id})")

    return {"user_id": user_id, "user_name": user.name}


def login_user(user):
    found_user = user_collection.find_one({"name": user.name})

    if not found_user or found_user["password"] != user.password:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "user_id": str(found_user["user_id"]),
        "user_name": found_user["name"],
    }
