
import json
import urllib.request
import urllib.error
import sentry_sdk


MODEL_NAME = "qwen3:0.6b"
OLLAMA_URL = "http://localhost:11434/api/chat"


SYSTEM_PROMPT = """
You are NOVA, a personal AI voice assistant.

Your role is to assist the user with questions, tasks,
information, and everyday conversations.

Be helpful, accurate, clear, and conversational.
Keep responses concise and suitable for spoken interaction.
Avoid unnecessary special characters.
"""


conversation_history = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


def generate_response(user_message):
    user_message = user_message.strip()

    if not user_message:
        return ""

    with sentry_sdk.start_span(
        name="NOVA AI Response Generation"
    ) as generation_span:

        generation_span.set_attribute(
            "nova.model",
            MODEL_NAME
        )

        messages = conversation_history + [
            {
                "role": "user",
                "content": user_message
            }
        ]

        try:
            with sentry_sdk.start_span(
                name="Ollama API Request"
            ) as ollama_span:

                ollama_span.set_attribute(
                    "nova.service",
                    "local_ollama"
                )

                request_data = {
                    "model": MODEL_NAME,
                    "messages": messages,
                    "stream": False,
                    "think": False,
                    "options": {
                        "temperature": 0.5,
                        "num_predict": 150,
                        "repeat_penalty": 1.1
                    }
                }

                request = urllib.request.Request(
                    OLLAMA_URL,
                    data=json.dumps(request_data).encode("utf-8"),
                    headers={
                        "Content-Type": "application/json"
                    }
                )

                with urllib.request.urlopen(
                    request,
                    timeout=120
                ) as response:

                    result = json.loads(
                        response.read().decode("utf-8")
                    )

            with sentry_sdk.start_span(
                name="NOVA Response Processing"
            ) as processing_span:

                assistant_response = (
                    result["message"]["content"].strip()
                )

                processing_span.set_attribute(
                    "nova.response_length",
                    len(assistant_response)
                )

            with sentry_sdk.start_span(
                name="NOVA Conversation Memory"
            ) as memory_span:

                conversation_history.append({
                    "role": "user",
                    "content": user_message
                })

                conversation_history.append({
                    "role": "assistant",
                    "content": assistant_response
                })

                memory_span.set_attribute(
                    "nova.history_length",
                    len(conversation_history)
                )

                if len(conversation_history) > 11:
                    conversation_history[:] = (
                        [conversation_history[0]]
                        + conversation_history[-10:]
                    )

            return assistant_response

        except urllib.error.URLError as error:
            sentry_sdk.capture_exception(error)
            return (
                "I cannot connect to my local AI engine right now. "
                "Please check whether Ollama is running."
            )

        except (KeyError, ValueError) as error:
            sentry_sdk.capture_exception(error)
            return (
                "I received an unexpected response from my AI engine."
            )

        except Exception as error:
            sentry_sdk.capture_exception(error)
            raise
