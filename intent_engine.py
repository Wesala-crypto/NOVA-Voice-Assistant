
from sentence_transformers import SentenceTransformer, util

# Load NOVA's pretrained NLP model
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# NOVA's initial intent dataset
intent_examples = {
    "OPEN_APPLICATION": [
        "Open Chrome",
        "Launch my browser",
        "Start Google Chrome",
        "I want to open an application",
        "Can you launch an app?"
    ],

    "GET_TIME": [
        "What time is it?",
        "Tell me the current time",
        "Can you check the time?"
    ],

    "GET_DATE": [
        "What is today's date?",
        "Tell me the date",
        "Which date is it today?"
    ],

    "GET_WEATHER": [
        "What is the weather today?",
        "Will it rain today?",
        "Tell me the weather forecast"
    ]
}

# Generate embeddings for all training examples
example_sentences = []
example_intents = []

for intent, examples in intent_examples.items():
    for example in examples:
        example_sentences.append(example)
        example_intents.append(intent)

example_embeddings = model.encode(
    example_sentences,
    convert_to_tensor=True
)


def recognize_intent(command):

    command_embedding = model.encode(
        command,
        convert_to_tensor=True
    )

    scores = util.cos_sim(
        command_embedding,
        example_embeddings
    )[0]

    best_match = scores.argmax().item()
    confidence = scores[best_match].item()

    if confidence < 0.45:
        return "UNKNOWN", confidence

    return example_intents[best_match], confidence
