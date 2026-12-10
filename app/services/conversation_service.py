from uuid import uuid4
from datetime import datetime, timezone

from app.database.mongodb import conversations_collection, messages_collection


def create_conversation(user_id: str, source: str) -> str:

    chat_id = str(uuid4())
    now = datetime.now(timezone.utc)

    conversation = {
        "_id": chat_id,
        "userId": user_id,
        "source": source,
        "createdAt": now,
        "updatedAt": now
    }

    conversations_collection.insert_one(conversation)

    return chat_id


def save_message(chat_id: str, userMessage: str, assistantResponse: str ) -> str:

    conversation = conversations_collection.find_one({
        "_id": chat_id
    })

    if conversation is None:
        raise ValueError("Conversation does not exist")

    now = datetime.now(timezone.utc)

    message = {
        "chatId": chat_id,
        "userMessage": userMessage,
        "assistantResponse": assistantResponse,
        "createdAt": now
    }

    result = messages_collection.insert_one(message)

    conversations_collection.update_one(
        {"_id": chat_id},
        {"$set": {"updatedAt": now}}
    )

    return result.inserted_id


def get_conversation_history(chat_id: str) -> list:

    messages = messages_collection.find(
        {"chatId": chat_id}
    ).sort([
        ("createdAt", 1),
        ("_id", 1)
    ])

    return list(messages)