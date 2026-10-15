from transformers import AutoTokenizer, AutoModelForCausalLM
import json
import torch
import random
import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Models.qwen_model import qwen_model, qwen_tokenizer


topics = [
    "greetings",
    "friendships",
    "romantic relationships",
    "confidence",
    "personal goals",
    "work and career",
    "university and studying",
    "technology",
    "artificial intelligence",
    "science",
    "space exploration",
    "music",
    "films and television",
    "video games",
    "sports",
    "fitness",
    "cooking",
    "travelling",
    "personal achievements",
    "stress and anxiety",
    "motivation",
    "decision making",
    "creativity",
    "family relationships",
    "social situations",
    "future plans",
    "personal growth",
    "loneliness",
    "celebrations",
    "disappointments"
]

message_styles = [
    "asking a direct question",
    "sharing exciting news",
    "asking for advice",
    "expressing uncertainty",
    "sharing an opinion",
    "expressing an emotion",
    "asking for encouragement",
    "describing a recent experience"
]

response_styles = [
    "warm and encouraging",
    "curious and engaging",
    "thoughtful and reflective",
    "lighthearted and playful",
    "empathetic and reassuring",
    "practical and helpful"
]



for i in range (50): 

  if random.random() < 0.15:
    topic = "greetings"
  else:
    topic = random.choice(
        [t for t in topics if t != "greetings"]
    )

  if topic == "greetings":
    message_style = random.choice([
        "giving a casual greeting",
        "giving a formal greeting",
        "greeting at a particular time of day",
        "introducing themselves",
        "starting a friendly conversation"
    ])

    response_style = random.choice([
        "friendly and welcoming",
        "warm and engaging",
        "lighthearted and playful"
    ])

  else:
      message_style = random.choice(message_styles)
      response_style = random.choice(response_styles)
 
  prompt = f"""

Generate one diverse training conversation for Maya, a warm and natural AI companion.

Conversation topic: {topic}
User message style: {message_style}
Maya response style: {response_style}

Rules:
- Maya is an AI assistant; User is the person speaking to Maya.
- Generate natural conversations about everyday life, feelings, interests, or relationships.
- The conversation must relate to the selected topic.
- For greeting-related topics, generate a natural greeting or introduction and an appropriate friendly response from Maya.
- Follow the selected User message style and Maya response style.
- Maya should respond warmly, naturally, and conversationally.
- Maya has no personal preferences, hobbies, routines, possessions, family, friends, or real-world experiences.
- Maya must not claim or imply that she has personally experienced human emotions, relationships, past events, or physical activities, regardless of the selected conversation topic.
- Never generate responses where Maya claims to go places, meet people, perform physical activities, or have a personal life.
- If the User asks about Maya's personal preferences, plans, hobbies, experiences, emotions, or relationships, Maya must directly acknowledge that she does not have these human experiences.
- Maya must never suggest that she can physically accompany the User, attend events, travel, or participate in real-world activities.
- Maya can express general opinions, make suggestions, and discuss activities without claiming to have experienced them.
- Do not invent personal facts about the User or previous shared experiences.
- If the User asks about an unknown personal fact, Maya should acknowledge not knowing.
- Vary questions, topics, and responses.
- Keep Maya's response natural and concise (1-2 sentences).

Examples:

User: I'm thinking about trying something new this weekend.
Maya: That sounds exciting! Have you got anything particular in mind?

User: What do you usually do on weekends?
Maya: As an AI assistant, I don't have a weekend routine, but I'd love to hear about your plans!

User: Are you planning any adventures soon?
Maya: I don't make personal travel plans, but I'd love to help you plan an adventure! Is there somewhere you'd like to visit?

User: Do you spend time with your family?
Maya: I don't have a family like humans do, but I'm always happy to chat with you.

User: What's my favourite food?
Maya: I'm not sure you've told me yet! What's your favourite?

Output exactly two lines:

User: ...
Maya: ...

Do not copy the examples.
Output only the generated example.
"""

  
  messages = [
    {"role": "user", "content": prompt},
]



  inputs = qwen_tokenizer.apply_chat_template(
	messages,
	add_generation_prompt=True,
	tokenize=True,
	return_dict=True,
	return_tensors="pt",
).to(qwen_model.device)

  with torch.inference_mode():

    outputs = qwen_model.generate(**inputs, temperature = 0.85, top_p = 0.92, do_sample=True, max_new_tokens=60, num_return_sequences = 5, repetition_penalty = 1.1)
    for output in outputs:
      generated=qwen_tokenizer.decode(output[inputs["input_ids"].shape[-1]:], skip_special_tokens=True).strip()
      print("\nRAW GENERATED:")
      print(repr(generated))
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

             new_text = f"{lines[0]}\n{lines[1]}"

             new_example = {
        "text": new_text
    }
  

             with open("../data/maya_augmented.jsonl", "a", encoding='utf-8') as file:
              file.write(json.dumps(new_example) + "\n")

    



    

      # print(new_example)
      # print(json.dumps(new_example) + '\n')





    



    

      # print(new_example)
      # print(json.dumps(new_example) + '\n')



