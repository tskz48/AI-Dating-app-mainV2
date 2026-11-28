from sentence_transformers import SentenceTransformer
import numpy as np
import json
import torch
from pathlib import Path
from mlx_lm import generate
from mlx_lm.sample_utils import make_sampler
from Models.qwen_model import qwen_model, qwen_tokenizer

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

MEMORY_FILE = Path(__file__).resolve().parent / "data" / "memories.json"

def extract_memory(user_message):
  memory_prompt =  f"""
Extract useful personal information explicitly stated by the User.

Rules:
- Extract only specific, confirmed facts, preferences, or interests about the User.
- Never infer, guess, or invent personal information.
- Do not extract information solely from questions.
- Do not extract vague or trivial statements such as "The user has a name".
- If a message contains both a question and an explicit personal fact,
  extract only the confirmed fact.
- If no useful personal information is provided, return NONE.
- Extract at most one memory.
- Write the memory in third person, starting with "The user" or "The user's".
- Classify the memory as preference, interest, or fact.
- The subject must always be "user".
- Return only valid JSON or NONE.

Examples:

User: My name is Alex.
Memory:
{{
    "text": "The user's name is Alex.",
    "subject": "user",
    "type": "fact"
}}

User: I enjoy hiking.
Memory:
{{
    "text": "The user enjoys hiking.",
    "subject": "user",
    "type": "interest"
}}

User: What is my name?
Memory:
NONE

User: How old am I?
Memory:
NONE

User: I'm 24 years old. Do you remember that?
Memory:
{{
    "text": "The user is 24 years old.",
    "subject": "user",
    "type": "fact"
}}

User: {user_message}
Memory:
"""

  messages = [
          {
              "role": "user",
              "content": memory_prompt
          }
      ]


  formatted_prompt = qwen_tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

  memory_text = generate(
    qwen_model,
    qwen_tokenizer,
    prompt=formatted_prompt,
    max_tokens=80,
    sampler=make_sampler(temp=0.0),
    verbose=False
).strip()

  print("RAW MEMORY EXTRACTION:", repr(memory_text))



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

  if not memory.get("text").startswith(("The user ", "The user's ")):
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

    memories = [
    memory for memory in memories
    if isinstance(memory, dict)
    and memory.get("subject") == "user"
    and isinstance(memory.get("text"), str)
    and memory["text"].strip().startswith(
        ("The user ", "The user's ")
    )
    and "?" not in memory["text"]
]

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















