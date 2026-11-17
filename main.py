
# ==========================================
# NOVA - PERSONAL VOICE ASSISTANT
# ==========================================

import pyttsx3
from datetime import datetime

from conversation_engine import generate_response


# ==========================================
# 1. INITIALIZE VOICE ENGINE
# ==========================================

nova = None

try:
    nova = pyttsx3.init()

    voices = nova.getProperty("voices")

    if voices:
        voice_index = 1 if len(voices) > 1 else 0
        nova.setProperty("voice", voices[voice_index].id)

except Exception as error:
    print(f"Voice engine initialization failed: {error}")
    print("NOVA will continue in text mode.")


# ==========================================
# 2. RESPONSE FUNCTION
# ==========================================

def respond(text):

    if not text:
        return

    print(f"\nNOVA: {text}")

    if nova is not None:
        try:
            nova.say(text)
            nova.runAndWait()

        except Exception as error:
            print(f"[Voice error: {error}]")


# ==========================================
# 3. BASIC ASSISTANT FUNCTIONS
# ==========================================

def greet():
    hour = datetime.now().hour

    if hour < 12:
        greeting = "Good morning"
    elif hour < 18:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"

    respond(f"{greeting}! How can I help you today?")


def introduce():
    respond(
        "I am NOVA, your personal AI assistant, "
        "created by Christopher Wesala. "
        "I am here to help you interact with computers "
        "and phones more naturally."
    )


def tell_time():
    current_time = datetime.now().strftime("%I:%M %p")
    respond(f"The current time is {current_time}.")


def tell_date():
    current_date = datetime.now().strftime("%A, %d %B %Y")
    respond(f"Today is {current_date}.")


def explain_purpose():
    respond(
        "I was created to serve as a personal AI assistant. "
        "My purpose is to make everyday tasks easier, "
        "provide useful information, and help people interact "
        "with computers and phones hands-free."
    )


def explain_capabilities():
    respond(
        "I can hold conversations, understand supported commands, "
        "tell you the time and date, and answer questions using "
        "my conversational intelligence engine. "
        "I am still being developed, and new abilities "
        "will be added as the project progresses."
    )


def show_help():
    respond(
        "You can ask me who I am, who created me, "
        "what my purpose is, what I can do, or ask me "
        "for the current time and date. "
        "You can also ask me general questions. "
        "Say goodbye or exit when you want to close NOVA."
    )


# ==========================================
# 4. TEXT NORMALIZATION
# ==========================================

def normalize_input(command):

    command = command.lower().strip()

    command = command.replace("'", "")

    for character in "?!.,;:":
        command = command.replace(character, " ")

    return " ".join(command.split())


# ==========================================
# 5. KEYWORD EXTRACTION
# ==========================================

stop_words = {
    "what", "is", "the", "a", "an", "me",
    "please", "you", "can", "tell", "about",
    "it", "now", "do", "does", "your", "my",
    "who", "how", "to", "of", "are",
    "i", "was", "were", "for", "and",
    "am", "this", "that", "with", "in",
    "on", "at", "would", "could", "should",
    "some", "many", "much", "there"
}


def extract_keywords(command):

    return [
        word for word in command.split()
        if word not in stop_words
    ]


# ==========================================
# 6. INTENT PHRASES
# ==========================================

intents = {

    "exit": [
        "exit",
        "quit",
        "shut down",
        "goodbye",
        "bye",
        "see you"
    ],

    "greeting": [
        "hello",
        "hi",
        "hey",
        "good morning",
        "good afternoon",
        "good evening"
    ],

    "introduction": [
        "who are you",
        "what is your name",
        "whats your name",
        "tell me your name",
        "tell me about yourself",
        "introduce yourself",
        "your identity"
    ],

    "creator": [
        "who created you",
        "who made you",
        "who built you",
        "who developed you",
        "who is your creator",
        "who is your developer"
    ],

    "purpose": [
        "why were you created",
        "what is your purpose",
        "why do you exist",
        "what were you made for",
        "what is your mission",
        "reason for existing"
    ],

    "capabilities": [
        "what can you do",
        "what are your abilities",
        "what are your capabilities",
        "how can you help me",
        "can you help me",
        "what do you do",
        "help me understand your abilities",
        "tell me about your abilities",
        "help me understand what you can do"
    ],

    "time": [
        "time",
        "what time is it",
        "tell me the time",
        "what is the time",
        "current time"
    ],

    "date": [
        "date",
        "what is todays date",
        "what is the date",
        "tell me the date",
        "todays date"
    ],

    "help": [
        "help",
        "what commands",
        "show me the commands",
        "available commands"
    ]
}


# ==========================================
# 7. INTENT KEYWORDS
# ==========================================

intent_keywords = {

    "exit": [
        "exit", "quit", "goodbye", "bye", "shutdown"
    ],

    "greeting": [
        "hello", "hi", "hey"
    ],

    "introduction": [
        "identity", "introduce", "yourself"
    ],

    "creator": [
        "created", "made", "built",
        "developed", "creator", "developer"
    ],

    "purpose": [
        "purpose", "mission", "exist"
    ],

    "capabilities": [
        "abilities", "capabilities"
    ],

    "time": [
        "time", "clock"
    ],

    "date": [
        "date"
    ],

    "help": [
        "commands"
    ]
}


# ==========================================
# 8. PHRASE MATCHING
# ==========================================

def matches(command, phrases):

    padded_command = f" {command} "

    for phrase in phrases:

        padded_phrase = f" {phrase} "

        if padded_phrase in padded_command:
            return True

    return False


# ==========================================
# 9. INTENT RECOGNITION
# ==========================================

def recognize_intent(command):

    command = normalize_input(command)
    keywords = extract_keywords(command)

    scores = {}

    for intent, phrases in intents.items():

        score = 0

        matching_phrases = [
            phrase for phrase in phrases
            if matches(command, [phrase])
        ]

        # Exact phrase matches receive higher scores.
        if matching_phrases:

            longest_phrase = max(
                matching_phrases,
                key=lambda phrase: len(phrase.split())
            )

            score += 100 + len(longest_phrase.split()) * 10

        # Keyword matches provide secondary evidence.
        for keyword in intent_keywords[intent]:

            if keyword in keywords:
                score += 1

        scores[intent] = score

    ranked_intents = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    best_intent, best_score = ranked_intents[0]

    if best_score == 0:
        return "unknown"

    # Avoid guessing when two intents have equal scores.
    if len(ranked_intents) > 1:

        second_score = ranked_intents[1][1]

        if best_score == second_score:
            return "unknown"

    return best_intent


# ==========================================
# 10. MULTIPLE INTENT RECOGNITION
# ==========================================

def recognize_multiple_intents(command):

    command = normalize_input(command)

    matched_phrases = []

    for intent, phrases in intents.items():

        for phrase in phrases:

            if matches(command, [phrase]):
                matched_phrases.append((intent, phrase))

    recognized_intents = []

    for intent, phrase in matched_phrases:

        # Ignore a shorter phrase contained inside
        # a longer phrase belonging to another intent.
        is_part_of_longer_phrase = any(
            other_intent != intent
            and phrase != other_phrase
            and f" {phrase} " in f" {other_phrase} "
            for other_intent, other_phrase in matched_phrases
        )

        if not is_part_of_longer_phrase:

            if intent not in recognized_intents:
                recognized_intents.append(intent)

    return recognized_intents


# ==========================================
# 11. CONVERSATION CONTEXT
# ==========================================

conversation_topic = None


def handle_follow_up(command):

    global conversation_topic

    follow_up_phrases = {

        "creator": [
            "tell me more",
            "more about him",
            "more about my creator",
            "who is he",
            "what does he do",
            "more information about him"
        ],

        "introduction": [
            "tell me more",
            "more about yourself",
            "what else should i know"
        ],

        "capabilities": [
            "tell me more",
            "what else can you do",
            "anything else"
        ],

        "purpose": [
            "tell me more",
            "why is that",
            "explain further"
        ]
    }

    phrases = follow_up_phrases.get(conversation_topic, [])

    if matches(command, phrases):

        if conversation_topic == "creator":

            respond(
                "My creator is Christopher Wesala. "
                "I don't have more verified personal information "
                "about him at the moment."
            )

            return True

    return False


# ==========================================
# 12. CONVERSATIONAL INTELLIGENCE
# ==========================================

def unknown_response(command):

    if not command.strip():
        return

    try:

        response = generate_response(command)

        if response:
            respond(response)
        else:
            respond("I couldn't generate a response to that.")

    except Exception as error:

        print(f"[Conversation engine error: {error}]")

        respond(
            "I'm having trouble accessing my conversational "
            "intelligence right now."
        )


# ==========================================
# 13. EXECUTE AN INTENT
# ==========================================

def execute_intent(intent):

    if intent == "exit":

        respond("Goodbye! NOVA is shutting down.")
        return False

    elif intent == "greeting":
        greet()

    elif intent == "introduction":
        introduce()

    elif intent == "creator":
        respond("I was created by Christopher Wesala.")

    elif intent == "purpose":
        explain_purpose()

    elif intent == "capabilities":
        explain_capabilities()

    elif intent == "time":
        tell_time()

    elif intent == "date":
        tell_date()

    elif intent == "help":
        show_help()

    return True


# ==========================================
# 14. PROCESS USER COMMANDS
# ==========================================

def process_command(command):

    global conversation_topic

    command = normalize_input(command)

    if not command:
        return True

    # Check whether the user mentioned multiple commands.
    multiple_intents = recognize_multiple_intents(command)

    if len(multiple_intents) > 1:

        for intent in multiple_intents:

            if not execute_intent(intent):
                return False

            if intent not in ["greeting", "help"]:
                conversation_topic = intent

        return True

    # Recognize a single intent.
    intent = recognize_intent(command)

    # Handle follow-up questions.
    if intent == "unknown":

        if handle_follow_up(command):
            return True

        unknown_response(command)
        return True

    # Execute the recognized command.
    if not execute_intent(intent):
        return False

    if intent not in ["greeting", "help"]:
        conversation_topic = intent

    return True


# ==========================================
# 15. NLU TESTING
# ==========================================

def run_nlu_tests():

    test_cases = [

        ("hello", "greeting"),
        ("HEY NOVA", "greeting"),
        ("please say hello", "greeting"),

        ("who are you", "introduction"),
        ("what is your name", "introduction"),
        ("introduce yourself", "introduction"),

        ("who created you", "creator"),
        ("who developed you", "creator"),

        ("why do you exist", "purpose"),
        ("what is your mission", "purpose"),

        ("what can you do", "capabilities"),
        ("what are your abilities", "capabilities"),
        ("can you help me", "capabilities"),

        ("what time is it", "time"),
        ("please tell me the time", "time"),

        ("what is todays date", "date"),
        ("please tell me the date", "date"),

        ("help", "help"),
        ("show me the commands", "help"),

        ("goodbye", "exit"),
        ("shut down", "exit"),

        # These must reach the conversational engine.
        ("tell me something unusual", "unknown"),
        ("what is quantum computing", "unknown"),
        ("name some landlocked countries in Africa", "unknown")
    ]

    passed = 0
    failed = 0

    print("\n========== NOVA NLU TESTS ==========\n")

    for command, expected in test_cases:

        actual = recognize_intent(command)

        if actual == expected:

            print(f"PASS: {command} -> {actual}")
            passed += 1

        else:

            print(
                f"FAIL: {command} | "
                f"Expected: {expected} | "
                f"Got: {actual}"
            )

            failed += 1

    print("\n========== TEST SUMMARY ==========")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total: {len(test_cases)}")


# ==========================================
# 16. MULTIPLE INTENT TESTING
# ==========================================

def run_multiple_intent_tests():

    test_cases = [

        (
            "what is the time and date",
            ["time", "date"]
        ),

        (
            "tell me your name and who created you",
            ["introduction", "creator"]
        ),

        (
            "say hello and tell me the time",
            ["greeting", "time"]
        ),

        (
            "help me understand your abilities",
            ["capabilities"]
        )
    ]

    passed = 0
    failed = 0

    print("\n======= MULTIPLE INTENT TESTS =======\n")

    for command, expected in test_cases:

        actual = recognize_multiple_intents(command)

        if actual == expected:

            print(f"PASS: {command} -> {actual}")
            passed += 1

        else:

            print(
                f"FAIL: {command} | "
                f"Expected: {expected} | "
                f"Got: {actual}"
            )

            failed += 1

    print("\n======= MULTIPLE INTENT SUMMARY =======")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total: {len(test_cases)}")


# ==========================================
# 17. START NOVA
# ==========================================

def start_nova():

    print("\n================================")
    print("       NOVA ASSISTANT")
    print("================================")

    print("NOVA is online!")
    print("Type 'help' to see available commands.")
    print("Type 'exit' to shut down NOVA.")
    print("================================\n")

    respond("NOVA is online. How can I help you?")

    while True:

        try:
            command = input("\nYou: ")

            if not command.strip():
                continue

            if not process_command(command):
                break

        except KeyboardInterrupt:

            respond("Goodbye! NOVA is shutting down.")
            break

        except EOFError:

            print("\nInput stream closed.")
            break


# ==========================================
# 18. MAIN ENTRY POINT
# ==========================================

if __name__ == "__main__":

    run_nlu_tests()

    run_multiple_intent_tests()

    start_nova()
