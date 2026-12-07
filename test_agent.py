
from agent import RestaurantAgent


# Create an instance of our AI agent
agent = RestaurantAgent()


print("=" * 50)
print("RESTAURANT AI AGENT")
print("Powered by Groq and Google Sheets")
print("Type 'exit' to close the assistant.")
print("=" * 50)


while True:

    user_input = input("\nCustomer: ").strip()

    if user_input.lower() in ["exit", "quit"]:

        print("\nAssistant: Thank you! Goodbye.")

        break

    if not user_input:
        continue

    response = agent.chat(user_input)

    print("\nAssistant:", response)
