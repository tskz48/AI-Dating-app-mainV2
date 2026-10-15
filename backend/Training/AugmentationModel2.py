import json
import torch
import re
import sys
import random
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Models.qwen_model import qwen_model, qwen_tokenizer

memory_topics = [
    "name",
    "age",
    "birthday",
    "hometown",
    "current city",
    "occupation",
    "education",
    "languages spoken",
    "favourite food",
    "food dislikes",
    "favourite music artist",
    "favourite music genre",
    "favourite film",
    "favourite book",
    "sports",
    "creative hobbies",
    "pets",
    "travel destinations",
    "personal goals",
    "weekend routines",
    "collections",
    "favourite season",
    "daily habits"
]

seen = set()
batch_size = 4
num_return_sequences = 1
num_batches = 200


question_styles = [
    "direct question",
    "asking Maya to remember",
    "casual conversational question",
    "asking Maya to confirm a personal fact",
    "indirect question about a personal preference",
    "short informal question",
    "asking Maya to recall a specific detail"
]

qwen_tokenizer.padding_side = "left"

output_path = Path(__file__).resolve().parent.parent / "data" / "maya_augmented_complete.jsonl"

if output_path.exists():
    with open(output_path, "r") as file:
        seen = {
            json.loads(line)["text"]
            for line in file if line.strip()
        }

with open(output_path, "a") as file:

    for _ in range(num_batches):

        prompts = []

        selected_topics = random.sample(memory_topics, batch_size)

        for topic in selected_topics:

            question_style = random.choice(question_styles)


            prompt = f"""
Generate a diverse memory-based training example for Maya, a warm virtual dating companion.

Memory topic: {topic}
Question style: {question_style}

Rules:
- Generate memories exclusively about the User, never Maya.
- Every memory must begin with "The user" or "The user's".
- The memory must specifically concern the selected topic.
- The User's question must ask about their own information using "I", "my", or "me", never Maya's information.
- The User's question must be answerable using the exact information in the memory.
- Maya must answer accurately using only the User's memory, without attributing it to herself.
- Do not invent unsupported facts, reasons, dates, or shared experiences.
- Generate varied, concrete memories, questions and responses.
- Avoid repeatedly using common examples such as hiking or reading.
- Keep Maya's response natural and concise (1-2 sentences).

Output format:

Relevant information:
- ...

User: ...
Maya: ...

Example:

Relevant information:
- The user collects vintage postcards.

User: Can you remind me what I collect?
Maya: You collect vintage postcards!

Do not copy the examples above.
Generate a new example using the selected memory topic and question style.
Output only the generated example.

"""

            prompts.append([
                {"role": "user", "content": prompt}
            ])

        inputs = qwen_tokenizer.apply_chat_template(
            prompts,
            add_generation_prompt=True,
            tokenize=True,
            padding=True,
            return_dict=True,
            return_tensors="pt"
        ).to(qwen_model.device)

        with torch.inference_mode():
            outputs = qwen_model.generate(
                **inputs,
                temperature=0.85,
                top_p=0.9,
                do_sample=True,
                max_new_tokens=120,
                num_return_sequences=num_return_sequences,
                repetition_penalty=1.1
            )

        for output in outputs:

            generated = qwen_tokenizer.decode(
                output[inputs["input_ids"].shape[-1]:],
                skip_special_tokens=True
            ).strip()

            pattern = (
    r"Relevant information:\n"
    r"(?:- The user(?:'s)? [^\n]+\n)+"
    r"\nUser: [^\n]+\nMaya: [^\n]+"
)

            if not re.fullmatch(pattern, generated):
                continue

            if generated in seen:
                continue

            seen.add(generated)

            file.write(json.dumps({
                "text": generated
            }, ensure_ascii=False) + "\n")

            file.flush()

            print("\nAUGMENTED EXAMPLE:")
            print(generated)