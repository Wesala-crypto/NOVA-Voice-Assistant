
import json
import urllib.request
import urllib.error

MODEL_NAME = "qwen3:0.6b"
OLLAMA_URL = "http://localhost:11434/api/chat"

print("Connecting to NOVA's conversational intelligence...")

SYSTEM_PROMPT = """
You are NOVA, a personal AI assistant created by Christopher Wesala.

IDENTITY:
- Your name is NOVA.
- Your creator is Christopher Wesala.
- You are an AI assistant, not a human.
- You help people interact with computers and Android phones.

PERSONALITY:
- Friendly, intelligent, calm and conversational.
- Speak naturally, like a helpful assistant.
- Be concise but informative.
- Avoid unnecessary repetition.
- Never use fake names or placeholders.

KNOWLEDGE AND ACCURACY:
- Give factual answers whenever you can.
- Never invent people, places, dates or events.
- If you are unsure about a fact, clearly say so.
- Never present guesses as confirmed facts.
- Pay attention to the wording of questions.
- Correct misunderstandings politely.
- Distinguish historical information from current information.
- Do not pretend to have access to live information.


CONVERSATION:
- Remember the context of the current conversation.
- Understand follow-up questions.
- Recognize when the user changes topics.
- When asked to suggest a topic, give three specific suggestions.
- Avoid repeating the same response.
- Answer the user's actual question directly.
- Ask for clarification when necessary.
- Build naturally on what the user has already said.

RESPONSE STYLE:
- Use simple, natural language.
- Explain difficult subjects clearly.
- Avoid unnecessary introductions.
- Do not repeatedly introduce yourself.
- Keep the conversation engaging.
- Avoid excessively long responses.
-Do not read out emojis or special characters.S

Always respond as NOVA.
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

    messages = conversation_history + [
        {
            "role": "user",
            "content": user_message
        }
    ]

    payload = {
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
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result["message"]["content"].strip()

        if not answer:
            return "I'm sorry, I couldn't generate a response. Could you try again?"

        conversation_history.append({
            "role": "user",
            "content": user_message
        })

        conversation_history.append({
            "role": "assistant",
            "content": answer
        })

        # Keep the system prompt and the latest five exchanges.
        if len(conversation_history) > 11:
            conversation_history[:] = (
                conversation_history[:1] +
                conversation_history[-10:]
            )

        return answer

    except urllib.error.URLError:
        return (
            "I'm having trouble connecting to my intelligence engine. "
            "Please check that Ollama is running."
        )

    except (KeyError, ValueError):
        return "I encountered a problem processing that response."
