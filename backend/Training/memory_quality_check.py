import json
import torch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Models.qwen_model import qwen_model, qwen_tokenizer

data_dir = Path(__file__).resolve().parent.parent / "data"

input_path = data_dir / "maya_augmented_complete.jsonl"
output_path = data_dir / "maya_memory_clean.jsonl"

passed = 0
rejected = 0

with open(input_path, "r") as source, open(output_path, "w") as output:

    for line in source:

        example = json.loads(line)
        text = example["text"]

        prompt = f"""
You are evaluating training data for Maya, a virtual dating companion.

Check the following example.

Accept only if:
- The relevant memories describe the User, never Maya.
- The User asks about their own information, not Maya's.
- Maya answers the User's question accurately using the memories.
- Maya does not attribute the User's memories to herself.
- Maya does not invent unsupported facts, reasons, dates or experiences.
- The format contains Relevant information, User and Maya.

If every condition is satisfied, respond PASS.
Otherwise, respond FAIL.

Example to evaluate:
{text}

Respond with only PASS or FAIL.
"""

        messages = [{"role": "user", "content": prompt}]

        inputs = qwen_tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt"
        ).to(qwen_model.device)

        with torch.inference_mode():
            outputs = qwen_model.generate(
                **inputs,
                max_new_tokens=5,
                do_sample=False
            )

        verdict = qwen_tokenizer.decode(
            outputs[0][inputs["input_ids"].shape[-1]:],
            skip_special_tokens=True
        ).strip()

        if verdict == "PASS":

            output.write(json.dumps({
                "text": text
            }, ensure_ascii=False) + "\n")

            passed += 1

        else:
            rejected += 1

        print(f"Verdict: {verdict}")

print(f"\nPassed: {passed}")
print(f"Rejected: {rejected}")