from app.database.mongodb import check_connection
from app.services.conversation_service import create_conversation


if __name__ == "__main__":

    check_connection()

    chat_id = create_conversation(
        user_id="user_001",
        source="cli"
    )

    print(f"Conversation created: {chat_id}")