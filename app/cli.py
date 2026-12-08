from app.services.chat import send_message
from app.services.conversation_service import (
    create_conversation,
    save_message
)

chat_id = None

while True:

    user_input = input("User: ").strip()

    if user_input.lower() in ("exit", "quit"):
        break

    
    if chat_id is None:
        chat_id = create_conversation(
            user_id="user_001",
            source="cli"
        )

        print(f"[CHAT] Conversation created: {chat_id}")

    response = send_message(user_input)

    result = response.parsed

    if result is None:
        print("LARS: No valid response received.")
        continue

    answer = result.answer
    save_message(chat_id, user_input, answer)

    print(f"LARS: {answer}")


