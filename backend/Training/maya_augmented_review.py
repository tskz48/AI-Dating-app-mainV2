import json
from sentence_transformers import SentenceTransformer
import numpy as np

similarity_model = SentenceTransformer("all-MiniLM-L6-v2")

greeting_examples = [
    "Hi!",
    "Hello!",
    "Hey Maya!",
    "Hi Maya!",
    "Good morning!",
    "Good evening!"
]

greeting_embeddings = similarity_model.encode(
    greeting_examples,
    normalize_embeddings=True
)

greeting_count = 0
max_greetings = 40
seen_examples = set()

kept_embeddings = []

with open("../data/maya_augmented.jsonl", "r", encoding="utf-8") as file:
    with open ("../data/maya_clean.jsonl", "w", encoding="utf-8") as clean_file:
        for line in file:

            if not line.strip():
                continue

            example = json.loads(line)
            text = example["text"].strip()

            user_part, maya_part = text.split("\nMaya:", 1)

            user_text = user_part.replace("User:", "").strip()
            maya_text = maya_part.strip()

            if text in seen_examples:
                continue

            embedding = similarity_model.encode(
    user_text,
    normalize_embeddings=True
)           
            
        
            is_greeting = np.max(greeting_embeddings @ embedding) >= 0.75

            if is_greeting:
             if greeting_count >= max_greetings:
               continue

            elif kept_embeddings:
              similarities = np.array(kept_embeddings) @ embedding

              if np.max(similarities) >= 0.85:
                    continue

            clean_file.write(json.dumps(example,ensure_ascii=False)+ '\n')
            kept_embeddings.append(embedding)
            seen_examples.add(text)
            if is_greeting:
             greeting_count += 1

                