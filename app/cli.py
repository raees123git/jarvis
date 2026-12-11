from app.llm.gemini import send_message
from app.services.conversation_service import (
    create_conversation,
    handle_new_message,
)

conversation_id = None

while True:

    user_input = input("User: ").strip()

    if user_input.lower() in ("exit", "quit"):
        break
 
    if conversation_id is None:
        conversation_id = create_conversation(
            user_id="user_001",
            source="cli"
        )

        print(f"[CHAT] Conversation created: {conversation_id}")

    response = handle_new_message(user_input, conversation_id, user_id="user_001")

    result = response.parsed

    if result is None:
        print("LARS: No valid response received.")
        continue

    answer = result.answer

    print(f"LARS: {answer}")


