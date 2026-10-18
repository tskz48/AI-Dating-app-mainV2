import json
import gc
import numpy as np
import mlx.core as mx

from mlx_lm import load, batch_generate
from mlx_lm.sample_utils import make_sampler


input_file = "../data/maya_emotions.jsonl"
output_file = "../data/maya_emotions_clean.jsonl"

USER_THRESHOLD = 0.83
MAYA_THRESHOLD = 0.92
BATCH_SIZE = 3


# -----------------------------------
# 1. Load examples and remove exact duplicates
# -----------------------------------

examples = []
seen_examples = set()

with open(input_file, "r", encoding="utf-8") as file:

    for line in file:

        if not line.strip():
            continue

        example = json.loads(line)
        text = example["text"].strip()

        user_part, maya_part = text.split("\nMaya:", 1)

        user_text = user_part.replace("User:", "", 1).strip()
        maya_text = maya_part.strip()

        if text in seen_examples:
            continue

        seen_examples.add(text)
        examples.append((example, user_text, maya_text))

print("Unique examples:", len(examples))

if not examples:
    raise SystemExit("No examples found.")


# -----------------------------------
# 2. Qwen emotional quality evaluation
# -----------------------------------

model, tokenizer = load(
    "mlx-community/Qwen2.5-1.5B-Instruct-4bit"
)

sampler = make_sampler(temp=0.0)

quality_examples = []

for start in range(0, len(examples), BATCH_SIZE):

    batch = examples[start:start + BATCH_SIZE]

    prompts = []

    for example, user_text, maya_text in batch:

        prompt = f"""
Evaluate this conversation between User and Maya,
an AI companion with simulated emotions.

User: {user_text}
Maya: {maya_text}

Identify Maya's dominant emotion:
sad, angry, happy, frustrated, supportive, neutral or other.

Judge Maya's emotion, not the User's emotion.
Do not rely on emojis alone.

Set valid to true ONLY if:
- User speaks directly to Maya or about their interaction.
- Maya expresses her own emotion, not merely sympathy.
- Maya responds meaningfully and naturally.
- Maya's emotional reaction is appropriate.
- Maya does not invent events or use insults.

Return only JSON:
{{"emotion": "label", "valid": true}}
"""

        messages = [
            {"role": "user", "content": prompt}
        ]

        encoded_prompt = tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True
        )

        prompts.append(encoded_prompt)

    results = batch_generate(
        model,
        tokenizer,
        prompts=prompts,
        sampler=sampler,
        max_tokens=96,
        prefill_batch_size=BATCH_SIZE,
        completion_batch_size=BATCH_SIZE,
        verbose=False
    )

    for example, response in zip(batch, results.texts):

        try:
            review = json.loads(
                response[
                    response.index("{"):
                    response.rindex("}") + 1
                ]
            )

            if (
                review.get("emotion") == example[0]["emotion"]
                and review.get("valid") is True
            ):
                quality_examples.append(example)

        except (ValueError, json.JSONDecodeError):
            continue

    print(
        f"Evaluated {start + len(batch)}/{len(examples)}"
    )


print("Passed Qwen evaluation:", len(quality_examples))

# Free memory before loading SentenceTransformer
del model, tokenizer, sampler, results

gc.collect()
mx.clear_cache()

if not quality_examples:
    raise SystemExit("No examples passed quality checks.")


# -----------------------------------
# 3. Semantic similarity filtering
# -----------------------------------

from sentence_transformers import SentenceTransformer

similarity_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

user_embeddings = similarity_model.encode(
    [item[1] for item in quality_examples],
    batch_size=32,
    normalize_embeddings=True
)

maya_embeddings = similarity_model.encode(
    [item[2] for item in quality_examples],
    batch_size=32,
    normalize_embeddings=True
)

kept_indices = {
    "sad": [],
    "angry": [],
    "happy": []
}

accepted_examples = []

for i, (example, user_text, maya_text) in enumerate(quality_examples):

    emotion = example["emotion"]

    previous = kept_indices[emotion]

    if previous:

        user_similarities = (
            user_embeddings[previous] @ user_embeddings[i]
        )

        maya_similarities = (
            maya_embeddings[previous] @ maya_embeddings[i]
        )

        if (
            np.max(user_similarities) >= USER_THRESHOLD
            or np.max(maya_similarities) >= MAYA_THRESHOLD
        ):
            continue

    accepted_examples.append(example)
    kept_indices[emotion].append(i)


# -----------------------------------
# 4. Save cleaned examples
# -----------------------------------

with open(output_file, "w", encoding="utf-8") as file:

    file.writelines(
        json.dumps(example, ensure_ascii=False) + "\n"
        for example in accepted_examples
    )


# -----------------------------------
# 5. Display results
# -----------------------------------

print("\nCleaning results:")

print("Unique examples:", len(examples))
print("Passed emotional quality:", len(quality_examples))

print(
    "Semantic duplicates removed:",
    len(quality_examples) - len(accepted_examples)
)

print("Final accepted examples:", len(accepted_examples))
print("Saved to:", output_file)       

