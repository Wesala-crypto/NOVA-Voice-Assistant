
# NOVA - PERSONAL VOICE ASSISTANT

import pyttsx3
from datetime import datetime


# ==========================================
# 1. INITIALIZE NOVA'S VOICE ENGINE
# ==========================================

nova = pyttsx3.init()

voices = nova.getProperty("voices")

if voices:
    nova.setProperty("voice", voices[1 if len(voices) > 1 else 0].id)


# ==========================================
# 2. RESPONSE FUNCTION
# ==========================================

def respond(text):
    print(f"NOVA: {text}")
    nova.say(text)
    nova.runAndWait()


# ==========================================
# 3. BASIC ASSISTANT FUNCTIONS
# ==========================================

def greet():
    respond("Hello! How can I help you today?")


def introduce():
    respond(
        "I am NOVA, your personal voice assistant. "
        "How may I help you today?"
    )


def tell_time():
    current_time = datetime.now().strftime("%I:%M %p")
    respond(f"The current time is {current_time}.")


def tell_date():
    current_date = datetime.now().strftime("%d %B %Y")
    respond(f"Today's date is {current_date}.")


def explain_purpose():
    respond(
        "I was created to serve as a personal voice assistant. "
        "My purpose is to make everyday tasks easier through voice commands, "
        "provide useful information, and help people interact "
        "with their computers and phones hands-free."
    )


def explain_capabilities():
    respond(
        "I can greet you, introduce myself, tell you the current time "
        "and date, and answer questions about my identity and purpose. "
        "Currently, I am still learning new abilities for improvement."
    )


def show_help():
    respond(
        "You can ask me to greet you, introduce myself, "
        "tell you the time or date, explain my purpose, "
        "or tell you who created me. "
        "You can also say exit to shut me down."
    )


# ==========================================
# 4. TEXT NORMALIZATION
# ==========================================

def normalize_input(command):

    command = command.lower()

    command = command.replace("'", "")

    for character in "?!.,;:":
        command = command.replace(character, " ")

    command = " ".join(command.split())

    return command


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
    "on", "at", "would", "could", "should"
}


def extract_keywords(command):

    words = command.split()

    keywords = []

    for word in words:

        if word not in stop_words:
            keywords.append(word)

    return keywords


# ==========================================
# 6. INTENT PHRASES
# ==========================================

intents = {

    "exit": [
        "exit", "quit", "shut down",
        "goodbye", "bye", "see you"
    ],

    "greeting": [
        "hello", "hi", "hey",
        "good morning", "good afternoon",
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
        "who created you", "who made you",
        "who built you", "who developed you",
        "who is your creator", "who is your developer"
    ],

    "purpose": [
        "why were you created", "what is your purpose",
        "why do you exist", "what were you made for",
        "what is your mission", "reason for existing"
    ],

    "capabilities": [
        "what can you do",
        "what are your abilities",
        "what are your capabilities",
        "how can you help me",
        "what do you do",
        "help me understand your abilities",
        "understand your abilities",
        "tell me about your abilities",
        "help me understand what you can do"
    ],

    "time": [
        "time", "what time is it",
        "tell me the time", "what is the time",
        "current time"
    ],

    "date": [
        "date", "what is todays date",
        "what is the date", "tell me the date",
        "todays date"
    ],

    "help": [
        "help", "what commands", "commands"
    ]
}


# ==========================================
# 7. KEYWORDS FOR EACH INTENT
# ==========================================

intent_keywords = {

    "exit": [
        "exit", "quit", "goodbye", "bye", "shutdown"
    ],

    "greeting": [
        "hello", "hi", "hey", "morning",
        "afternoon", "evening"
    ],

    "introduction": [
        "name", "identity", "introduce", "yourself"
    ],

    "creator": [
        "created", "made", "built", "developed",
        "creator", "developer"
    ],

    "purpose": [
        "purpose", "mission", "reason", "exist"
    ],

    "capabilities": [
        "abilities", "capabilities", "assist", "offer"
    ],

    "time": [
        "time", "clock"
    ],

    "date": [
        "date", "today", "day"
    ],

    "help": [
        "help", "commands"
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
# 9. INTENT SCORING
# ==========================================

def recognize_intent(command):

    command = normalize_input(command)

    keywords = extract_keywords(command)

    scores = {}

    for intent in intents:

        score = 0

        matching_phrases = [
            phrase for phrase in intents[intent]
            if matches(command, [phrase])
        ]

        if matching_phrases:

            longest_phrase = max(
                matching_phrases,
                key=lambda phrase: len(phrase.split())
            )

            score += 10 + (len(longest_phrase.split()) * 2)

        for keyword in intent_keywords[intent]:

            if keyword in keywords:
                score += 1

        scores[intent] = score

    sorted_scores = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    best_intent, best_score = sorted_scores[0]

    if best_score == 0:
        return "unknown"

    if len(sorted_scores) > 1:

        second_score = sorted_scores[1][1]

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

        is_part_of_longer_phrase = any(
            other_intent != intent
            and phrase != other_phrase
            and phrase in other_phrase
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

    if conversation_topic == "creator":

        follow_up_phrases = [
            "tell me more",
            "more about him",
            "more about my creator",
            "who is he",
            "what does he do",
            "more information about him"
        ]

        if matches(command, follow_up_phrases):

            respond(
                "You're asking about my creator, Christopher Wesala. "
                "I don't have more personal information about him yet."
            )

            return True

    return False


# ==========================================
# 12. FALLBACK RESPONSES
# ==========================================

def unknown_response(command):

    keywords = extract_keywords(command)

    if not keywords:

        respond(
            "I didn't quite understand that. "
            "Could you please repeat your question?"
        )

    else:

        respond(
            "I'm not sure I understood your request. "
            "Try using different words or say help "
            "to hear the commands I currently understand."
        )


# ==========================================
# 13. PROCESS USER COMMANDS
# ==========================================

def process_command(command):

    global conversation_topic

    command = normalize_input(command)

    intent = recognize_intent(command)

    if intent == "unknown":

        if handle_follow_up(command):
            return True

    if intent == "exit":

        respond("Goodbye! See you later.")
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

    else:

        unknown_response(command)

        return True

    if intent not in ["greeting", "help"]:
        conversation_topic = intent

    return True


# ==========================================
# 14. NLU TESTING
# ==========================================

def run_nlu_tests():

    test_cases = [

        ("hello", "greeting"),
        ("HEY NOVA", "greeting"),
        ("please say hello", "greeting"),

        ("who are you", "introduction"),
        ("introduce yourself", "introduction"),

        ("who created you", "creator"),
        ("who developed you", "creator"),

        ("why do you exist", "purpose"),
        ("what is your mission", "purpose"),

        ("what can you do", "capabilities"),
        ("what are your abilities", "capabilities"),
        ("help me understand your abilities", "capabilities"),

        ("what time is it", "time"),
        ("please tell me the time", "time"),
        ("what is the current time", "time"),

        ("what is todays date", "date"),
        ("please tell me the date", "date"),

        ("help", "help"),
        ("show me the commands", "help"),

        ("goodbye", "exit"),
        ("shut down", "exit"),

        ("tell me something unusual", "unknown"),
        ("what is quantum computing", "unknown")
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

    if failed == 0:
        print("All NLU test cases passed!")

    else:
        print("Some tests need improvement.")


# ==========================================
# 15. MULTIPLE INTENT TESTING
# ==========================================

def run_multiple_intent_tests():

    test_cases = [

        ("what is the time and date", ["time", "date"]),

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
# 16. START NOVA
# ==========================================

def start_nova():

    print("==============================")
    print("       NOVA ASSISTANT")
    print("==============================")

    print("NOVA is online!")
    print("Type 'help' to see available commands.")
    print("Type 'exit' to shut down NOVA.")
    print("NOVA is ready to help.")

    respond("NOVA is online. How can I help you?")

    while True:

        command = input("You: ")

        if not command.strip():
            continue

        if not process_command(command):
            break


# ==========================================
# 17. RUN NOVA
# ==========================================

if __name__ == "__main__":
    run_nlu_tests()
    run_multiple_intent_tests()
    run_multiple_intent_tests()
    start_nova()
