from app.services.chat import send_message


def main_agent(user_input: str) -> None:
    response = send_message(user_input)
    print(response.text)
    print("----------------------------------------------")


def main() -> None:
    while True:
        user_input = input("enter your question: ")
        main_agent(user_input)


if __name__ == "__main__":
    main()

# cli running command
# python -m app.cli