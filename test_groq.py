
from services.groq_service import get_llm_response


# Initial system instructions
messages = [
    {
        "role": "system",
        "content": (
            "You are a friendly restaurant assistant. "
            "Respond politely and professionally. "
            "Keep your responses short and helpful. "
            "Do not invent food prices or availability. "
            "Do not claim that an order has been placed. "
            "You do not have access to restaurant "
            "data or ordering tools yet."
        )
    }
]


print("=" * 45)
print("RESTAURANT AI ASSISTANT")
print("Type 'exit' to close the chatbot.")
print("=" * 45)


while True:

    # Get customer message
    user_input = input("\nYou: ").strip()

    # Exit chatbot
    if user_input.lower() in ["exit", "quit"]:

        print("Assistant: Thank you! Goodbye.")

        break

    # Ignore empty messages
    if not user_input:

        continue

    # Add user message to conversation
    messages.append({
        "role": "user",
        "content": user_input
    })

    try:

        # Get response from Groq
        assistant_response = get_llm_response(
            messages
        )

        # Display response
        print(
            "\nAssistant:",
            assistant_response
        )

        # Save response in conversation
        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

    except Exception as error:

        # Remove failed user message
        messages.pop()

        print("\nAn error occurred:")
        print(error)
