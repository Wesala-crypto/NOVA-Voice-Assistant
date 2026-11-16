from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

sentences = [
    "Open Chrome",
    "Launch my browser",
    "What is the weather today?",
    "Start Google Chrome"
]

embeddings = model.encode(sentences)

similarity = util.cos_sim(embeddings, embeddings)

print("\nNOVA NLP SIMILARITY TEST\n")

for i, sentence in enumerate(sentences):
    print(f"{sentence}")

print("\nSIMILARITY SCORES:\n")
print(similarity)