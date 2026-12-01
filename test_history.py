
from database.chat_history import (
    create_conversation,
    save_message,
    get_conversations,
    get_messages
)

# Your existing test account has user ID 1
user_id = 1

# Create conversation
conversation_id = create_conversation(
    user_id,
    "My First VAMY Chat"
)

print("Conversation created:", conversation_id)

# Save user question
save_message(
    user_id,
    conversation_id,
    "user",
    "What happens after placing an order?"
)

# Save chatbot answer
save_message(
    user_id,
    conversation_id,
    "assistant",
    "The restaurant receives the order and starts preparing it."
)

print("\nConversation list:")

for conversation in get_conversations(user_id):
    print(conversation)

print("\nSaved messages:")

messages = get_messages(user_id, conversation_id)

for message in messages:
    print(message["role"], ":", message["content"])

print("\nChat history test successful!")
