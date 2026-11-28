from datasets import load_dataset
from pathlib import Path

dataset = load_dataset(
    "json",
    data_files="../data/maya_emotions_qwen.jsonl",
    split="train"
)

# 80% training, 20% temporary
train_temp = dataset.train_test_split(
    test_size=0.2,
    seed=42
)

# Split remaining 20% equally
val_test = train_temp["test"].train_test_split(
    test_size=0.5,
    seed=42
)

train_dataset = train_temp["train"]
val_dataset = val_test["train"]
test_dataset = val_test["test"]

output_dir = Path("../data/emotion_training")
output_dir.mkdir(parents=True, exist_ok=True)

train_dataset.to_json(
    output_dir / "train.jsonl",
    force_ascii=False
)

val_dataset.to_json(
    output_dir / "valid.jsonl",
    force_ascii=False
)

test_dataset.to_json(
    output_dir / "test.jsonl",
    force_ascii=False
)

print("Training examples:", len(train_dataset))
print("Validation examples:", len(val_dataset))
print("Testing examples:", len(test_dataset))