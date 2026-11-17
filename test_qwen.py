from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_NAME = "Qwen/Qwen3-0.6B"

print("Downloading Qwen tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

print("Downloading Qwen model...")

model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    torch_dtype="auto"
)

print("\nQwen3 loaded successfully!")