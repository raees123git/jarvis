from datetime import datetime, timezone
from bson import ObjectId
from google.genai import types
from app.llm.gemini import send_message
from app.database.mongodb import conversations_collection, messages_collection
from pymongo import ReturnDocument
from app.services.normalization.gemini_normalization import normalize_parts, part_to_genai_part
from app.tools.tools import tools_list
from app.schemas.messages import ChatResponse
from fastapi import HTTPException



def conversation_title(message: str) -> str:
    title = " ".join(message.split())
    return title[:77].rstrip() + "…" if len(title) > 80 else title or "New chat"


def create_conversation_and_reply(user_id: str, message: str, source: str):
    now = datetime.now(timezone.utc)
    
    conversation = {
            "_id": ObjectId(),
            "user_id": user_id,
            "source": source,
            "created_at": now,
            "updated_at": now,
        }
    
    if message is not None:
            conversation["title"] = conversation_title(message)

    result = conversations_collection.insert_one(conversation)
    chat_id = str(result.inserted_id)

    reply_text = handle_new_message(message, chat_id, user_id)
    return ChatResponse(message=reply_text, chat_id=chat_id)



def send_message_in_conversation(chat_id: str, user_id: str, message: str) -> ChatResponse:
    if not conversation_belongs_to_user(chat_id, user_id):
        raise HTTPException(status_code=404, detail="Conversation not found")

    reply_text = handle_new_message(message, chat_id, user_id)
    return ChatResponse(message=reply_text, chat_id=chat_id)
    



def save_message(content: dict, conversation_id: str | ObjectId, user_id):
    conversation_id = ObjectId(conversation_id)

    # print(f"Saving message for conversation {conversation_id} and user {user_id}: {content}")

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


def get_conversation_history(conversation_id: str | ObjectId) -> list[types.Content] :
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

    save_message(
        {
            "role": "user",
            "parts": [{"type": "text", "text": user_input}],
        },
        conversation_id,
        user_id,
    )

    contents = get_conversation_history(conversation_id)
    tools_by_name = {tool.__name__: tool for tool in tools_list}
    request_count = 0

    while True:
        response = send_message(contents)
        request_count += 1

        if not response.function_calls:
            break

        if request_count >= 30:
            raise RuntimeError("Gemini reached the request limit before answering")

        model_turn = response.candidates[0].content
        tool_calls = []

        for part in model_turn.parts:
            call = part.function_call
            if call is None:
                continue

            tool_call = {
                "type": "tool_call",
                "tool_call_id": call.id,
                "tool_name": call.name,
                "arguments": dict(call.args or {}),
            }
            if part.thought_signature is not None:
                tool_call["thought_signature"] = part.thought_signature

            tool_calls.append(tool_call)

        save_message(
            {"role": "model", "parts": tool_calls},
            conversation_id,
            user_id,
        )

        tool_results = []
        for call in tool_calls:
            name = call["tool_name"]
            tool = tools_by_name.get(name)

            if tool is None:
                output = {"error": f"Unknown tool: {name}"}
            else:
                try:
                    output = {"result": tool(**call["arguments"])}
                except Exception:
                    output = {"error": f"Tool {name} failed"}

            tool_results.append({
                "type": "tool_result",
                "tool_call_id": call["tool_call_id"],
                "tool_name": name,
                "output": output,
                "is_error": "error" in output,
            })

        save_message(
            {"role": "tool", "parts": tool_results},
            conversation_id,
            user_id,
        )

        contents.append(model_turn)
        contents.append(types.Content(
            role="user",
            parts=[part_to_genai_part(result) for result in tool_results],
        ))


    reply_text = (
        response.parsed.answer
        if response.parsed is not None and getattr(response.parsed, "answer", None)
        else (response.text or "I couldn't generate a response.")
    )


    save_message(
        {
            "role": "model",
            "parts": [{"type": "text", "text": reply_text}],
        },
        conversation_id,
        user_id,
    )

    return reply_text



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
    ).sort([("created_at", 1), ("_id", 1)])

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
