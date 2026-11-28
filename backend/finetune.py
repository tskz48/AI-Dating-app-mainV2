
import subprocess
import sys
import shutil
from pathlib import Path

BACKEND = Path(__file__).resolve().parent
ADAPTERS = BACKEND / "adapters"
DATA = BACKEND / "data" / "emotions_training"

V1 = ADAPTERS / "maya_emotions"
V2 = ADAPTERS / "maya_emotions_v2"

QWEN_MODEL_NAME = "mlx-community/Qwen2.5-1.5B-Instruct-4bit"

# Use V2 if it exists, otherwise use V1
source = V2 if V2.exists() else V1

# Continue fine-tuning the existing adapter
subprocess.run([
    sys.executable, "-m", "mlx_lm", "lora",
    "--model", QWEN_MODEL_NAME,
    "--train",
    "--test",
    "--data", str(DATA),
    "--config", str(source / "adapter_config.json"),
    "--resume-adapter-file",
    str(source / "adapters.safetensors"),
    "--adapter-path", str(V2),
    "--iters", "100",
    "--batch-size", "1",
    "--grad-checkpoint"
], check=True)

print("Fine-tuning and evaluation completed.")
print(f"Overwritten adapter saved to {V2}")
