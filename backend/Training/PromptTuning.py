
import json
import random
import torch

from pathlib import Path
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PromptTuningConfig, TaskType, get_peft_model


# -----------------------------------
# Configuration
# -----------------------------------

model_path = "../Models/mayaV2-gpt2"
data_path = "../data/maya_emotions.jsonl"
output_path = Path("../Models/emotion_prompts")

tokenizer = AutoTokenizer.from_pretrained(model_path)

# -----------------------------------
# Configuration
# -----------------------------------

EMOTIONS = ["angry", "happy", 'sad']

NUM_VIRTUAL_TOKENS = 8
MAX_LENGTH = 192
BATCH_SIZE = 4
EPOCHS = 20
LEARNING_RATE = 0.03
PATIENCE = 4

random.seed(42)
torch.manual_seed(42)

device = torch.device(
    "mps" if torch.backends.mps.is_available() else "cpu"
)

print("Training device:", device)



if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token



# -----------------------------------
# Load dataset
# -----------------------------------

with open(data_path, "r", encoding="utf-8") as file:
    dataset = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

print("Total examples:", len(dataset))


# -----------------------------------
# Tokenise conversations
# -----------------------------------

def prepare_example(example):

    conversation = example["text"]

    if "\nMaya:" not in conversation:
        return None

    user_part, maya_response = conversation.split(
        "\nMaya:", 1
    )

    if not user_part.startswith("User:"):
        return None

    maya_response = maya_response.strip()

    if not maya_response:
        return None

    # Input context
    prompt = user_part + "\nMaya:"

    # Target response
    response = " " + maya_response

    prompt_ids = tokenizer.encode(
        prompt,
        add_special_tokens=False
    )

    response_ids = tokenizer.encode(
        response,
        add_special_tokens=False
    )

    response_ids.append(tokenizer.eos_token_id)

    input_ids = prompt_ids + response_ids

    # Ignore the User message and Maya prefix in the loss
    labels = (
        [-100] * len(prompt_ids)
        + response_ids
    )

    if len(input_ids) > MAX_LENGTH - NUM_VIRTUAL_TOKENS:
        return None

    return {
        "input_ids": input_ids,
        "labels": labels
    }


# -----------------------------------
# Pad examples in each batch
# -----------------------------------

def collate_fn(batch):

    max_len = max(
        len(example["input_ids"])
        for example in batch
    )

    input_ids = []
    attention_masks = []
    labels = []

    for example in batch:

        length = len(example["input_ids"])
        padding = max_len - length

        input_ids.append(
            example["input_ids"]
            + [tokenizer.pad_token_id] * padding
        )

        attention_masks.append(
            [1] * length + [0] * padding
        )

        labels.append(
            example["labels"] + [-100] * padding
        )

    return {
        "input_ids": torch.tensor(input_ids),
        "attention_mask": torch.tensor(attention_masks),
        "labels": torch.tensor(labels)
    }


# -----------------------------------
# Train one emotion at a time
# -----------------------------------

for emotion in EMOTIONS:


    print(f"\n========== Training {emotion} ==========")

    emotion_examples = [
        prepare_example(example)
        for example in dataset
        if example["emotion"] == emotion
    ]

    emotion_examples = [
        example
        for example in emotion_examples
        if example is not None
    ]

    print("Valid examples:", len(emotion_examples))

    if len(emotion_examples) < 10:
        print("Not enough examples. Skipping.")
        continue

    random.Random(42).shuffle(emotion_examples)

    split_index = int(len(emotion_examples) * 0.8)

    train_data = emotion_examples[:split_index]
    val_data = emotion_examples[split_index:]

    train_loader = DataLoader(
        train_data,
        batch_size=BATCH_SIZE,
        shuffle=True,
        collate_fn=collate_fn
    )

    val_loader = DataLoader(
        val_data,
        batch_size=BATCH_SIZE,
        shuffle=False,
        collate_fn=collate_fn
    )

    print("Training examples:", len(train_data))
    print("Validation examples:", len(val_data))

    model = AutoModelForCausalLM.from_pretrained(model_path)
    model.config.use_cache = False

    # Create trainable soft prompt embeddings
    peft_config = PromptTuningConfig(
        task_type=TaskType.CAUSAL_LM,
        num_virtual_tokens=NUM_VIRTUAL_TOKENS
    )

    model2 = get_peft_model(
        model,
        peft_config
    ).to(device)

    model2.print_trainable_parameters()

    trainable_params = [
    name
    for name, param in model2.named_parameters()
    if param.requires_grad
]

    print("Trainable parameters:", trainable_params)

    optimizer = torch.optim.AdamW(
        [p for p in model2.parameters() if p.requires_grad],
        lr=LEARNING_RATE
    )

    best_val_loss = float("inf")
    epochs_without_improvement = 0

    save_path = output_path / emotion

    # -----------------------------------
    # Training loop
    # -----------------------------------

    for epoch in range(EPOCHS):

        model2.train()
        train_loss = 0.0

        for batch in train_loader:

            batch = {
                key: value.to(device)
                for key, value in batch.items()
            }

            optimizer.zero_grad()

            outputs = model2(**batch)
            loss = outputs.loss

            loss.backward()
            optimizer.step()

            train_loss += loss.item()

        train_loss /= len(train_loader)

        # -----------------------------------
        # Validation
        # -----------------------------------

        model2.eval()
        val_loss = 0.0

        with torch.no_grad():

            for batch in val_loader:

                batch = {
                    key: value.to(device)
                    for key, value in batch.items()
                }

                outputs = model2(**batch)
                val_loss += outputs.loss.item()

        val_loss /= len(val_loader)

        print(
            f"Emotion: {emotion} | "
            f"Epoch: {epoch + 1}/{EPOCHS} | "
            f"Train Loss: {train_loss:.4f} | "
            f"Val Loss: {val_loss:.4f}"
        )

        # Save the best adapter
        if val_loss < best_val_loss:

            best_val_loss = val_loss
            epochs_without_improvement = 0

            model2.save_pretrained(save_path)

            print("Improved validation loss. Adapter saved.")

        else:

            epochs_without_improvement += 1

            if epochs_without_improvement >= PATIENCE:
                print("Early stopping triggered.")
                break

    print(f"Best validation loss: {best_val_loss:.4f}")
    print(f"Adapter saved to: {save_path}")

    del model
    del model2
    del optimizer

    if device.type == "mps":
        torch.mps.empty_cache()

print("\nAll emotion training completed.")
