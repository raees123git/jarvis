from datetime import datetime, timezone
from bson import ObjectId
from google.genai import types
from app.llm.gemini import send_message
from app.database.mongodb import conversations_collection, messages_collection
from pymongo import ReturnDocument
from app.services.normalization.gemini_normalization import normalize_parts, part_to_genai_part


def conversation_title(message: str) -> str:
    title = " ".join(message.split())
    return title[:77].rstrip() + "…" if len(title) > 80 else title or "New chat"


def create_conversation(user_id: str, source: str, *, first_message: str | None = None) -> str:
    now = datetime.now(timezone.utc)

    conversation = {
        "_id": ObjectId(),
        "user_id": user_id,
        "source": source,
        "created_at": now,
        "updated_at": now,
    }
    if first_message is not None:
        conversation["title"] = conversation_title(first_message)

    result = conversations_collection.insert_one(conversation)
    return str(result.inserted_id)


def save_message(content: dict, conversation_id: str | ObjectId, user_id):
    conversation_id = ObjectId(conversation_id)

    print(f"Saving message for conversation {conversation_id} and user {user_id}: {content}")

    conversation = conversations_collection.find_one({"_id": conversation_id})
    if conversation is None:
        raise ValueError("Conversation does not exist")

    now = datetime.now(timezone.utc)

    role = content.get("role")
    if role not in ("user", "model", "tool"):
        raise ValueError(f"Invalid message role: {role}")

    parts = normalize_parts(content.get("parts"))

    updated_conversation = conversations_collection.find_one_and_update(
        {"_id": conversation_id},
        {
            "$set": {"updated_at": now},
        },
        return_document=ReturnDocument.AFTER,
    )


    if updated_conversation is None:
        raise ValueError("Conversation does not exist")

    message = {
        "conversation_id": conversation_id,
        "user_id": user_id,
        "role": role,
        "parts": parts,
        "created_at": now,
    }

    result = messages_collection.insert_one(message)

    return result.inserted_id


def get_conversation_history(conversation_id: str | ObjectId) -> list[types.Content]:
    conversation_id = ObjectId(conversation_id)

    docs = messages_collection.find({"conversation_id": conversation_id}).sort([
        ("created_at", 1),
        ("_id", 1),
    ])


    contents: list[types.Content] = []
    for doc in docs:
        sdk_parts = []
        for part in doc.get("parts", []):
            p = part_to_genai_part(part)
            if p is not None:
                sdk_parts.append(p)

        
        if not sdk_parts:
            continue

        role = "model" if doc.get("role") == "model" else "user"
        contents.append(types.Content(role=role, parts=sdk_parts))

    return contents


def handle_new_message(user_input: str, conversation_id: str | ObjectId, user_id):
    conversation_id = ObjectId(conversation_id)

    user_message = {
        "role": "user",
        "parts": [
            {
                "type": "text",
                "text": user_input,
            }
        ],
    }


    save_message(user_message, conversation_id, user_id)

    contents = get_conversation_history(conversation_id)
    response = send_message(contents)

    afc_history = getattr(response, "automatic_function_calling_history", None) or []
    new_turns = afc_history[len(contents):]
    pending_call_ids = []  # Tracks IDs from the preceding tool_call turn

    for turn in new_turns:
        db_parts = []
        role = "model"

        for part in turn.parts:
            if part.function_call:
                role = "model"
                call_id = part.function_call.id
                pending_call_ids.append(call_id)
                tool_part = {
                    "type": "tool_call",
                    "tool_call_id": call_id,
                    "tool_name": part.function_call.name,
                    "arguments": dict(part.function_call.args or {}),
                }
                if getattr(part, "thought_signature", None):
                    tool_part["thought_signature"] = part.thought_signature
                db_parts.append(tool_part)

            elif part.function_response:
                role = "tool"
                
                call_id = part.function_response.id or (
                    pending_call_ids.pop(0) if pending_call_ids else None
                )
                db_parts.append({
                    "type": "tool_result",
                    "tool_call_id": call_id,
                    "tool_name": part.function_response.name,
                    "output": dict(part.function_response.response or {}),
                })


        if db_parts:
            save_message(
                {
                    "role": role,
                    "parts": db_parts,
                },
                conversation_id,
                user_id,
            )


    assistant_text = response.parsed.answer if getattr(response, "parsed", None) else ""

    assistant_message = {
        "role": "model",
        "parts": [
            {
                "type": "text",
                "text": assistant_text,
            }
        ],
    }
    save_message(assistant_message, conversation_id, user_id)

    return response



def conversation_belongs_to_user(conversation_id: str, user_id: str) -> bool:
    if not ObjectId.is_valid(conversation_id):
        return False

    return conversations_collection.find_one(
        {"_id": ObjectId(conversation_id), "user_id": user_id},
        {"_id": 1},
    ) is not None


def message_text(message: dict) -> str:
    return "\n".join(
        part["text"]
        for part in message.get("parts", [])
        if part.get("type") == "text" and isinstance(part.get("text"), str) and part["text"]
    )


def list_conversations(user_id: str) -> list[dict]:
    conversations = conversations_collection.find(
        {"user_id": user_id},
        {"title": 1},
    ).sort([("updated_at", -1), ("_id", -1)])

    summaries = []
    for conversation in conversations:
        title = conversation.get("title")
        if not title:
            first_message = messages_collection.find_one(
                {"conversation_id": conversation["_id"], "user_id": user_id, "role": "user"},
                {"parts": 1},
                sort=[("sequence", 1), ("_id", 1)],
            )
            title = conversation_title(message_text(first_message or {}))
        summaries.append({"id": str(conversation["_id"]), "title": title})
    return summaries


def read_conversation(conversation_id: str, user_id: str) -> list[dict] | None:
    if not conversation_belongs_to_user(conversation_id, user_id):
        return None

    messages = messages_collection.find(
        {
            "conversation_id": ObjectId(conversation_id),
            "user_id": user_id,
            "role": {"$in": ["user", "model"]},
        },
        {"role": 1, "parts": 1},
    ).sort([("sequence", 1), ("_id", 1)])

    transcript = []
    for message in messages:
        text = message_text(message)
        if text.strip():
            transcript.append({
                "id": str(message["_id"]),
                "role": "user" if message["role"] == "user" else "assistant",
                "text": text,
            })
    return transcript
