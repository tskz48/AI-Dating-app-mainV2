from sentence_transformers import SentenceTransformer
import numpy as np
import json
import torch
from pathlib import Path
from Models.memory_model import memory_model, memory_tokenizer

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

MEMORY_FILE = Path(__file__).resolve().parent / "data" / "memories.json"

def extract_memory(user_message):
  memory_prompt = f"""
Extract information about the User that is worth remembering
for future conversations.

Rules:
- Extract memories exclusively about the User, never Maya.
- Only extract facts explicitly stated by the User.
- Do not infer, guess, expand, or invent information.
- Ignore information about Maya or other people.
- Store useful information such as names, preferences, interests,
  and established personal facts.
- Write memories in third person, beginning with "The user" or "The user's".
- The subject must always be "user".

Classify each memory using exactly one type:
- preference
- interest
- fact

Examples:

User: My favourite food is sushi.
Memory:
{{
    "text": "The user's favourite food is sushi.",
    "subject": "user",
    "type": "preference"
}}

User: I enjoy hiking.
Memory:
{{
    "text": "The user enjoys hiking.",
    "subject": "user",
    "type": "interest"
}}

User: Do you enjoy hiking?
Memory:
NONE

If no useful User information is explicitly stated, respond NONE.

Otherwise, return valid JSON only.
Do not include markdown or explanations.

User: {user_message}

Memory:
"""

  messages = [
          {
              "role": "user",
              "content": memory_prompt
          }
      ]

  inputs = memory_tokenizer.apply_chat_template(
          messages,
          add_generation_prompt=True,
          tokenize=True,
          return_dict=True,
          return_tensors="pt"
      ).to(memory_model.device)

  with torch.inference_mode():

          outputs = memory_model.generate(
              **inputs,
              do_sample=False,
              max_new_tokens=80
          )

  memory_text = memory_tokenizer.decode(
          outputs[0][inputs["input_ids"].shape[-1]:],
          skip_special_tokens=True
      ).strip()

  if memory_text.upper() == "NONE":
      return None


  memory_text = memory_text.strip()

  if memory_text.startswith("```json"):
        memory_text = memory_text[7:]

  if memory_text.startswith("```"):
        memory_text = memory_text[3:]

  if memory_text.endswith("```"):
        memory_text = memory_text[:-3]

  memory_text = memory_text.strip()
  
  try:
        memory = json.loads(memory_text)
  except json.JSONDecodeError:
        print("Invalid memory JSON:", memory_text)
        return None
  
 
  valid_types = {
        "preference",
        "interest",
        "fact"
    }

  if memory.get("subject") != "user" :
        return None

  if memory.get("type") not in valid_types:
        return None

  if not memory.get("text"):
        return None


  return memory




def load_memories():

    if not MEMORY_FILE.exists():
        return []

    with open(MEMORY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_memories(memories):

    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(
            memories,
            file,
            ensure_ascii=False,
            indent=2
        )


def store_memory(memory):

    memories = load_memories()


    for existing_memory in memories:
        if (
            existing_memory["text"].strip().lower()
            == memory["text"].strip().lower()
        ):
            print("MEMORY ALREADY EXISTS")
            return


    memories.append(memory)

    save_memories(memories)


def retrieve_memories(query, top_k=3):

    memories = load_memories()

    if not memories:
        return []

    memory_texts = [
        memory["text"]
        for memory in memories
    ]

    query_embedding = embedding_model.encode(
        query,
        normalize_embeddings=True
    )

    memory_embeddings = embedding_model.encode(
        memory_texts,
        normalize_embeddings=True
    )

    similarities = memory_embeddings @ query_embedding

    best_indices = np.argsort(similarities)[::-1][:top_k]

    return [
        memories[index]
        for index in best_indices
    ]


def format_memories(memories):

    if not memories:
        return ""

    return "\n".join(
        f"- {memory['text']}"
        for memory in memories
    )















