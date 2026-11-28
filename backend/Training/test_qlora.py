from mlx_lm import load, generate
from mlx_lm.sample_utils import make_sampler

MODEL_NAME = "mlx-community/Qwen2.5-1.5B-Instruct-4bit"

ADAPTER_PATH = "../adapters/maya_emotions"

model, tokenizer = load(
    MODEL_NAME,
    adapter_path=ADAPTER_PATH
)

system_prompt = """
You are Maya, a warm and emotionally expressive AI companion.

Respond naturally to the user's message.
Express appropriate emotions directly through conversational tone.
Be firm when insulted, warm when appreciated, and empathetic when
the user is upset.

Avoid excessive emotional reactions.
Use 0–2 appropriate emojis.
"""

user_message = "I don't like you anymore"

messages = [
    {
        "role": "system",
        "content": system_prompt
    },
    {
        "role": "user",
        "content": user_message
    }
]

formatted_prompt = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

response = generate(
    model,
    tokenizer,
    prompt=formatted_prompt,
    max_tokens=80,
    sampler=make_sampler(temp=0.0),
    verbose=False
)

print("User:", user_message)
print("Maya:", response)