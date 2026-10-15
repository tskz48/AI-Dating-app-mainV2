from transformers import AutoTokenizer, AutoModelForCausalLM

MEMORY_MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"

memory_tokenizer = AutoTokenizer.from_pretrained(
    MEMORY_MODEL_NAME
)

memory_model = AutoModelForCausalLM.from_pretrained(
    MEMORY_MODEL_NAME,
    device_map="auto"
)

memory_model.eval()