
from app.agent.agent import MyAgent
from app.services.conversation import ConversationManager
from app.core.database import initialize_database


initialize_database()

agent = MyAgent()
manager = ConversationManager()

session_id = "toby_session_001"


def chat(user_message):

    # Retrieve existing conversation history.
    messages = manager.get_or_create(session_id)

    # Remember where new messages begin.
    previous_count = len(messages)

    # Execute the agent.
    response = agent.run(user_message, messages)

    # Save only newly generated messages.
    new_messages = messages[previous_count:]

    for message in new_messages:
        manager.save_message(session_id, message)

    print("\nAgent:", response)


chat("What is my name, what app am I building, and what does it do?")
