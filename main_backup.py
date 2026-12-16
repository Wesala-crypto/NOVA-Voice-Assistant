
import os
import pyttsx3
import sentry_sdk

from datetime import datetime
from dotenv import load_dotenv

# ==========================================
# 0. ENVIRONMENT AND SENTRY CONFIGURATION
# ==========================================

# Load environment variables from .env
load_dotenv()

# Initialize Sentry monitoring and tracing
sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    traces_sample_rate=float(
        os.getenv("SENTRY_TRACES_SAMPLE_RATE", "1.0")
    ),
)

from conversation_engine import generate_response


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
# 2. NOVA SPEAKING FUNCTION
# ==========================================

def speak(text):
    print(f"NOVA: {text}")
    engine.say(text)
    engine.runAndWait()


# ==========================================
# 3. GREETING
# ==========================================

def greet_user():
    current_hour = datetime.now().hour

    if current_hour < 12:
        greeting = "Good morning"
    elif current_hour < 18:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"

    speak(f"{greeting}. I am NOVA, your personal voice assistant.")


# ==========================================
# 4. MAIN ASSISTANT LOOP
# ==========================================

def main():

    greet_user()

    speak("How can I help you today?")

    while True:

        try:
            user_input = input("YOU: ").strip()

            if not user_input:
                continue

            # ==================================
            # 5. EXIT COMMAND
            # ==================================

            if user_input.lower() in ["exit", "quit", "goodbye", "stop"]:

                speak("Goodbye. Have a great day.")
                break

            # ==================================
            # 6. PROCESS USER REQUEST
            # ==================================

            response = generate_response(user_input)

            if response:
                speak(response)
            else:
                speak("I could not generate a response.")

        except KeyboardInterrupt:
            speak("Shutting down NOVA.")
            break

        except Exception as error:
            sentry_sdk.capture_exception(error)
            print(f"ERROR: {error}")
            speak("Something went wrong. Please try again.")


# ==========================================
# 7. START NOVA
# ==========================================

if __name__ == "__main__":
    main()
