
import os
import pyttsx3
import sentry_sdk
import speech_recognition as sr

from datetime import datetime
from dotenv import load_dotenv
from conversation_engine import generate_response
from app_launcher import launch_app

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
        speak("I cannot connect to the speech recognition service.")
        return None

    except Exception as error:
        sentry_sdk.capture_exception(error)
        print(f"MICROPHONE ERROR: {error}")
        speak("I encountered a microphone problem.")
        return None

# ==========================================
# 5. HANDLE APPLICATION COMMANDS
# ==========================================

def handle_app_command(user_input):

    command = user_input.lower().strip()

    prefixes = ("open ", "launch ", "start ")

    for prefix in prefixes:

        if command.startswith(prefix):

            app_name = command[len(prefix):].strip()
            app_name = app_name.rstrip(" .!?")

            if not app_name:
                return "Which application would you like me to open?"

            with sentry_sdk.start_span(
                name="NOVA Application Launch"
            ) as span:

                result = launch_app(app_name)

                span.set_attribute(
                    "launch.success",
                    bool(result.get("success"))
                )

                span.set_attribute(
                    "launch.platform",
                    result.get("platform", "windows")
                )

            return result.get(
                "message",
                "I could not launch that application."
            )

    return None

# ==========================================
# 6. GREETING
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
# 7. MAIN ASSISTANT LOOP
# ==========================================

def main():

    try:

        # Initial greeting
        greet_user()
        speak("How can I help you today?")

        while True:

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

            # Handle application-launch commands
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

        # Handle interruption anywhere in NOVA's lifecycle
        print("\nNOVA: Shutting down...")

    except Exception as error:

        sentry_sdk.capture_exception(error)
        print(f"ERROR: {error}")

    finally:

        # Stop the speech engine without starting another speech loop
        try:
            engine.stop()
        except Exception:
            pass

# ==========================================
# 8. START NOVA
# ==========================================

if __name__ == "__main__":
    main()
