from datetime import datetime, timezone
from bson import ObjectId
from google.genai import types
from app.llm.gemini import send_message
from app.database.mongodb import conversations_collection, messages_collection
from pymongo import ReturnDocument
from app.services.normalization.gemini_normalization import _normalize_parts, _part_to_genai_part


def create_conversation(user_id: str, source: str) -> str:
    now = datetime.now(timezone.utc)

    conversation = {
        "_id": ObjectId(),
        "user_id": user_id,
        "source": source,
        "sequence": 0,
        "created_at": now,
        "updated_at": now,
    }

    result = conversations_collection.insert_one(conversation)
    return str(result.inserted_id)


def save_message(content: dict, conversation_id: str | ObjectId, user_id):
    conversation_id = ObjectId(conversation_id)

    conversation = conversations_collection.find_one({"_id": conversation_id})
    if conversation is None:
        raise ValueError("Conversation does not exist")

    now = datetime.now(timezone.utc)

    role = content.get("role")
    if role not in ("user", "model", "tool"):
        raise ValueError(f"Invalid message role: {role}")

    parts = _normalize_parts(content.get("parts"))

    # Atomically increment last_sequence and check existence in one round-trip
    updated_conversation = conversations_collection.find_one_and_update(
        {"_id": conversation_id},
        {
            "$inc": {"sequence": 1},
            "$set": {"updated_at": now},
        },
        return_document=ReturnDocument.AFTER,
    )


    if updated_conversation is None:
        raise ValueError("Conversation does not exist")

    sequence = updated_conversation["sequence"]

    message = {
        "conversation_id": conversation_id,
        "user_id": user_id,
        "role": role,
        "sequence": sequence,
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
        sdk_parts = [
            p
            for part in doc.get("parts", [])
            if (p := _part_to_genai_part(part)) is not None
        ]
        if not sdk_parts:
            continue

        # Gemini expects "user" for user turns and function/tool responses, and "model" for assistant turns and function calls.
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

        # 3. Extract and persist intermediate tool calls and tool results from AFC history
    afc_history = getattr(response, "automatic_function_calling_history", None) or []
    new_turns = afc_history[len(contents):]

    for turn in new_turns:
        db_parts = []
        role = "model"

        for part in turn.parts:
            if part.function_call:
                role = "model"
                tool_part = {
                    "type": "tool_call",
                    "tool_call_id": part.function_call.id,
                    "tool_name": part.function_call.name,
                    "arguments": dict(part.function_call.args or {}),
                }
                if getattr(part, "thought_signature", None):
                    tool_part["thought_signature"] = part.thought_signature
                db_parts.append(tool_part)

            elif part.function_response:
                role = "tool"
                db_parts.append({
                    "type": "tool_result",
                    "tool_call_id": part.function_response.id,
                    "tool_name": part.function_response.name,
                    "output": dict(part.function_response.response or {}),
                })

        if db_parts:
            save_message(
                {
                    "role": role,
                    "is_visible": False,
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

