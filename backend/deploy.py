
import os
import json
import time
import subprocess
from pathlib import Path
from urllib.request import urlopen


ADAPTER_PATH = (
    Path(__file__).resolve().parent
    / "adapters"
    / "maya_adapter_v2"
)

SERVICE_NAME = "com.maya.backend"
HEALTH_URL = "http://127.0.0.1:8000/health"

def deploy():

    # 1. Verify updated adapter exists
    adapter_file = ADAPTER_PATH / "adapters.safetensors"

    if not adapter_file.is_file():
        raise FileNotFoundError(
            f"Adapter not found: {adapter_file}"
        )

    # 2. Restart FastAPI
    service = f"gui/{os.getuid()}/{SERVICE_NAME}"

    subprocess.run(
        ["launchctl", "kickstart", "-k", service],
        check=True
    )

    # 3. Check whether FastAPI is ready
    for _ in range(60):
        try:
            with urlopen(HEALTH_URL, timeout=2) as response:
                status = json.load(response)

            if status.get("model_ready"):
                print("Deployment successful")
                return

        except (OSError, ValueError):
            pass

        time.sleep(2)

    raise RuntimeError("Maya deployment failed")


if __name__ == "__main__":
    deploy()
