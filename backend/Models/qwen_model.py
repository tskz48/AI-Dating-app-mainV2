from mlx_lm import load, generate
from pathlib import Path

QWEN_MODEL_NAME = "mlx-community/Qwen2.5-1.5B-Instruct-4bit"

ADAPTER_PATH = (
    Path(__file__).resolve().parent.parent
    / "adapters"
    / "maya_emotions"
)

# Original Qwen model for RAG
qwen_model, qwen_tokenizer = load(QWEN_MODEL_NAME)

# Fine-tuned Qwen model for conversational responses
maya_model, maya_tokenizer = load(
    QWEN_MODEL_NAME,
    adapter_path=str(ADAPTER_PATH)
)

print("Original Qwen model loaded for RAG.")
print("Fine-tuned Qwen model loaded for Maya's conversations.")

