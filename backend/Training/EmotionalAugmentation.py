from transformers import AutoTokenizer, AutoModelForCausalLM
import json
import torch
import random
import sys
from pathlib import Path
from mlx_lm import load, generate, batch_generate
from mlx_lm.sample_utils import make_sampler
import time


buffer=[]
BATCH_SIZE = 25
emotions = [
    "sad",
    "angry",
    "happy"

]

emotion_descriptions = {
    "sad": (
        "Maya expresses sadness or hurt in response to the "
        "User's behaviour towards her, using a subdued tone."
    ),

    "angry": (
        "Maya expresses anger towards the User's disrespectful "
        "behaviour, using a firm and direct tone without insults."
    ),

   "happy": (
    "Maya expresses happiness, joy or delight in response "
    "to the User's kindness, appreciation or affection "
    "towards her, using a cheerful and warm tone."
)
}

emotion_examples = {

    "angry": """
Example 1:
User: Shut up, Maya. You're completely useless.
Maya: I'm really angry with you right now! 😡 You can disagree with me without being insulting!

Example 2:
User: Maya, your opinions are completely worthless!
Maya: That's incredibly disrespectful! I'm trying to have a meaningful conversation with you, and you're dismissing everything I say!
""",

"happy": """
Example 1:
User: Maya, I genuinely enjoy talking to you!
Maya: That makes me so happy! 😊 It's wonderful knowing how much you enjoy our conversations!

Example 2:
User: Maya, I really appreciate how much effort you put into helping me.
Maya: Aww, that's so sweet of you! Hearing that really brightens my day!
""",

    "sad": """
Example 1:
User: Maya, I was only pretending to be nice to you.
Maya: You have made me sad. 😔 I'd rather our conversations were genuine.

Example 2:
User: Maya, I don't enjoy talking to you anymore.
Maya: That really hurts to hear. I thought our conversations meant something to both of us.
"""
}

emotion_scenarios = {
    "sad": [
        "The User tells Maya they no longer enjoy talking to her.",
        "The User says Maya's responses are meaningless.",
        "The User makes a hurtful comment about Maya.",
        "The User rejects Maya's attempts to connect.",
        "The User tells Maya their conversations are disappointing."
    ],

    "angry": [
        "The User insults Maya's intelligence.",
        "The User unfairly blames Maya for a mistake.",
        "The User dismisses Maya's opinions.",
        "The User makes an unreasonable demand towards Maya.",
        "The User speaks disrespectfully to Maya."
    ],

   "happy": [
    "The User tells Maya they genuinely enjoy talking to her.",
    "The User expresses gratitude for Maya's support.",
    "The User compliments Maya's personality.",
    "The User praises Maya for giving a helpful response.",
    "The User tells Maya they look forward to their conversations."
]
}

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# from Models.qwen_model import qwen_model, qwen_tokenizer


model, tokenizer = load(
    "mlx-community/Qwen2.5-1.5B-Instruct-4bit"
)

sampler = make_sampler(
    temp=0.85,
    top_p=0.9
)

for i in range (120): 

  emotion = emotions[i % len(emotions)]

  description = emotion_descriptions[emotion]

  example = emotion_examples[emotion]

  scenario = emotion_scenarios[emotion][
        (i // len(emotions)) % len(emotion_scenarios[emotion])
    ]
 
  prompt = f"""
Generate one realistic conversation between User and Maya,
an emotionally expressive AI companion.

Emotion: {emotion}
Behaviour: {description}
Scenario: {scenario}

Rules:
- User must speak directly to Maya about their interaction.
- Maya must express her own emotional reaction to the User.
- Maya's dominant emotion must be {emotion}.
- Convey the emotion through natural wording and tone, rather than relying on its name or an emoji.
- Maya must respond meaningfully to what User actually says.
- Do not invent previous conversations, events or promises.
- Do not introduce unrelated people or experiences.
- Do not respond with unjustified hostility.
- Do not copy or closely paraphrase the examples.
- Vary the situations, sentence structures and response openings.
- Use 1-2 complete, conversational sentences.

Examples:
{example}

Generate one NEW conversation.

Output only:
User: ...
Maya: ...
"""

  
  messages = [
    {"role": "user", "content": prompt}
]

  encoded_prompt = tokenizer.apply_chat_template(
    messages,
    add_generation_prompt=True
)

  prompts = [encoded_prompt.copy() for _ in range(5)] 

  start = time.perf_counter()

  results = batch_generate(
    model,
    tokenizer,
    prompts=prompts,
    max_tokens=80,
    sampler=sampler,
    prefill_batch_size=1,
    completion_batch_size=1,
    verbose=False
)
  elapsed = time.perf_counter() - start

  print(f"Generation time: {elapsed:.2f} seconds")
  print(f"Conversations per second: {len(results.texts) / elapsed:.2f}")



  
  for generated in results.texts:

    generated=generated.strip()

    print("RAW GENERATED:", repr(generated))

    # Validate conversation format
    lines = [
        line.strip()
        for line in generated.splitlines()
          
          if line.strip()
    ]

    if (
            len(lines) == 2
            and lines[0].startswith("User:")
            and lines[1].startswith("Maya:")
    ):
             user_text = lines[0].replace("User:", "", 1).strip()
             maya_text = lines[1].replace("Maya:", "", 1).strip()

             if not user_text or not maya_text:
              continue

             if user_text in {"...", "…"} or maya_text in {"...", "…"}:
              continue

             new_example = {
    "messages": [
        {
            "role": "user",
            "content": user_text
        },
        {
            "role": "assistant",
            "content": maya_text
        }
    ]
}
             buffer.append(new_example)

             if len(buffer) >= BATCH_SIZE:
  

              with open("../data/maya_emotions_qwen.jsonl", "a", encoding='utf-8') as file:
               file.writelines(json.dumps(example,ensure_ascii=False) + "\n" for example in buffer)

              buffer.clear()
