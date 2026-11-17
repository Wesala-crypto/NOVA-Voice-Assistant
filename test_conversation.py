
from conversation_engine import generate_response

print("\n========== NOVA CONVERSATION TEST ==========")
print("Talk to NOVA. Type 'exit' to stop.\n")

while True:
    message = input("You: ")

    if message.lower().strip() == "exit":
        print("NOVA: Goodbye!")
        break

    response = generate_response(message)

    print(f"NOVA: {response}\n")
