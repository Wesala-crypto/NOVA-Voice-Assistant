import os
import re
import pyttsx3
import sentry_sdk
import speech_recognition as sr

from datetime import datetime
from dotenv import load_dotenv

from conversation_engine import generate_response
from intent_engine import recognize_intent
from app_discovery import find_application, launch_discovered_app
from browser_engine import open_google_search


# ==========================================
# 0. ENVIRONMENT AND SENTRY CONFIGURATION
# ==========================================

load_dotenv()

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    traces_sample_rate=float(
        os.getenv("SENTRY_TRACES_SAMPLE_RATE", "1.0")
    ),
)


# ==========================================
# 1. INITIALIZE TEXT TO SPEECH
# ==========================================

engine = pyttsx3.init()

voices = engine.getProperty("voices")

if len(voices) > 1:
    engine.setProperty("voice", voices[1].id)

engine.setProperty("rate", 170)
engine.setProperty("volume", 1.0)


# ==========================================
# 2. INITIALIZE SPEECH RECOGNITION
# ==========================================

recognizer = sr.Recognizer()

MICROPHONE_INDEX = 1


# ==========================================
# 3. NOVA SPEAKING FUNCTION
# ==========================================

def speak(text):
    print(f"NOVA: {text}")

    engine.say(text)
    engine.runAndWait()


# ==========================================
# 4. LISTEN TO USER
# ==========================================

def listen_to_user():

    try:
        with sentry_sdk.start_span(
            name="NOVA Voice Recognition"
        ) as span:

            span.set_attribute(
                "microphone_index",
                MICROPHONE_INDEX
            )

            with sr.Microphone(
                device_index=MICROPHONE_INDEX
            ) as source:

                print("NOVA: Listening...")

                recognizer.adjust_for_ambient_noise(
                    source,
                    duration=0.5
                )

                audio = recognizer.listen(
                    source,
                    timeout=8,
                    phrase_time_limit=10
                )

            print("NOVA: Recognizing speech...")

            text = recognizer.recognize_google(audio)

            span.set_attribute(
                "recognition_status",
                "success"
            )

            print(f"YOU: {text}")

            return text.strip()

    except sr.WaitTimeoutError:
        print("NOVA: I didn't hear anything.")
        return None

    except sr.UnknownValueError:
        speak("Sorry, I didn't understand that.")
        return None

    except sr.RequestError as error:
        sentry_sdk.capture_exception(error)

        speak(
            "I cannot connect to the speech recognition service."
        )

        return None

    except Exception as error:
        sentry_sdk.capture_exception(error)

        print(f"MICROPHONE ERROR: {error}")

        speak("I encountered a microphone problem.")

        return None


# ==========================================
# 5. EXTRACT APPLICATION NAME FROM COMMAND
# ==========================================

def extract_application_query(user_input):
    """Remove common voice-command phrases before searching."""

    query = user_input.strip().strip(" ?.!,")

    query = re.sub(
        r"^(?:hey\s+nova[, ]*)?"
        r"(?:(?:please|could you|can you|would you|will you)\s+)?"
        r"(?:open|launch|start|run|bring up)\s+",
        "",
        query,
        flags=re.IGNORECASE
    )

    query = re.sub(
        r"\s+(?:for me|please)$",
        "",
        query,
        flags=re.IGNORECASE
    )

    return query.strip()


# ==========================================
# 6. HANDLE GOOGLE SEARCH COMMANDS
# ==========================================

def handle_search_command(user_input):
    """Recognize voice commands requesting a Google search."""

    command = re.sub(
        r"^hey\s+nova[\s,]*",
        "",
        user_input.strip(),
        flags=re.IGNORECASE
    )

    # Supported Google search command formats
    search_patterns = [
        r"^(?:please\s+)?search\s+google\s+for\s+(.+)$",
        r"^(?:please\s+)?google\s+search\s+for\s+(.+)$",
        r"^(?:please\s+)?search\s+for\s+(.+)$",
        r"^(?:please\s+)?look\s+up\s+(.+)$",
    ]

    query = None

    for pattern in search_patterns:

        match = re.match(
            pattern,
            command,
            flags=re.IGNORECASE
        )

        if match:
            query = match.group(1).strip()
            break

    # Return if this is not a search command
    if not query:
        return None

    # Remove polite endings and punctuation
    query = re.sub(
        r"\s+(?:for me|please)$",
        "",
        query,
        flags=re.IGNORECASE
    ).strip(" ?.!,")

    if not query:
        return "What would you like me to search for?"

    # Open Google search in the browser
    try:

        with sentry_sdk.start_span(
            name="NOVA Google Search"
        ) as span:

            result = open_google_search(query)

            span.set_attribute(
                "search.success",
                result["success"]
            )

            span.set_attribute(
                "search.provider",
                "Google"
            )

        return result["message"]

    except Exception as error:

        sentry_sdk.capture_exception(error)

        print(f"GOOGLE SEARCH ERROR: {error}")

        return "I encountered a problem while searching Google."


# ==========================================
# 7. HANDLE APPLICATION COMMANDS
# ==========================================

def handle_app_command(user_input):
    """Recognize and handle application-opening commands."""

    # Remove the wake phrase before checking the command
    command = re.sub(
        r"^hey\s+nova[\s,]*",
        "",
        user_input.strip(),
        flags=re.IGNORECASE
    )

    # Detect application-opening phrases directly
    launch_command = re.match(
        r"^(?:(?:please|could you|can you|would you|will you)\s+)?"
        r"(?:open|launch|start|run|bring up)\b",
        command,
        flags=re.IGNORECASE
    )

    # Use the AI intent model when direct detection fails
    if not launch_command:

        intent = recognize_intent(user_input)

        if intent != "OPEN_APPLICATION":
            return None

    # Extract the requested application name
    app_query = extract_application_query(user_input)

    if not app_query:
        return "Which application would you like me to open?"

    # Search dynamically discovered applications
    app = find_application(app_query)

    if not app:
        return (
            f"I couldn't find an installed application "
            f"matching {app_query}. Please try its application name."
        )

    # Handle multiple matching applications
    if app.get("ambiguous"):

        names = [
            item["name"]
            for item in app["matches"][:5]
        ]

        return (
            "I found several matching applications: "
            + ", ".join(names)
            + ". Please tell me which one you want."
        )

    # Launch the discovered application
    with sentry_sdk.start_span(
        name="NOVA Application Launch"
    ) as span:

        success = launch_discovered_app(app["path"])

        span.set_attribute("launch.success", success)
        span.set_attribute("launch.platform", "windows")

    if success:
        return f"Opening {app['name']}."

    return f"I found {app['name']}, but couldn't open it."


# ==========================================
# 8. GREETING
# ==========================================

def greet_user():

    current_hour = datetime.now().hour

    if current_hour < 12:
        greeting = "Good morning"

    elif current_hour < 18:
        greeting = "Good afternoon"

    else:
        greeting = "Good evening"

    speak(
        f"{greeting}. I am NOVA, your personal voice assistant."
    )


# ==========================================
# 9. MAIN ASSISTANT LOOP
# ==========================================

def main():

    try:

        # Welcome the user
        greet_user()

        speak("How can I help you today?")

        while True:

            # Listen for a voice command
            user_input = listen_to_user()

            if not user_input:
                continue

            # Handle exit commands
            if user_input.lower() in [
                "exit",
                "quit",
                "goodbye",
                "stop"
            ]:

                speak("Goodbye. Have a great day.")
                break

            # Handle Google search commands first
            search_response = handle_search_command(user_input)

            if search_response is not None:
                speak(search_response)
                continue

            # Handle application-opening commands
            app_response = handle_app_command(user_input)

            if app_response is not None:
                speak(app_response)
                continue

            # Handle normal AI conversations
            response = generate_response(user_input)

            if response:
                speak(response)

            else:
                speak("I could not generate a response.")

    except KeyboardInterrupt:
        print("\nNOVA: Shutting down...")

    except Exception as error:
        sentry_sdk.capture_exception(error)

        print(f"ERROR: {error}")

    finally:

        # Stop the speech engine safely
        try:
            engine.stop()

        except Exception:
            pass


# ==========================================
# 10. START NOVA
# ==========================================

if __name__ == "__main__":
    main()
