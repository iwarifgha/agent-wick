from app.agent.agent import MyAgent
from app.services.conversation import ConversationManager

agent = MyAgent()
conversation_manager = ConversationManager()

# Create a conversation session
session_id = "user_001"

messages = conversation_manager.get_or_create(session_id)


# First interaction
response1 = agent.run(
    "My name is Toby and I am building an app called Raver.", messages
)

print("\nAgent:", response1)


# Second interaction
response2 = agent.run("What is my name and what app am I building?", messages)

print("\nAgent:", response2)


# Third interaction
response3 = agent.run("What is my app about? I told you earlier.", messages)

print("\nAgent:", response3)
