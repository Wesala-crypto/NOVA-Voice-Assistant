
from intent_engine import recognize_intent

commands = [
    "Could you launch my browser?",
    "I need to know what time it is",
    "What's today's date?",
    "Is it going to rain?",
    "Tell me something interesting"
]

for command in commands:

    intent, confidence = recognize_intent(command)

    print(f"\nCommand: {command}")
    print(f"Intent: {intent}")
    print(f"Similarity: {confidence:.4f}")
