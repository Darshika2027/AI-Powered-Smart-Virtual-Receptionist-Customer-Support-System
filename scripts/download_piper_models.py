from pathlib import Path
from urllib.request import urlretrieve
import sys

models = Path("models/piper")
models.mkdir(parents=True, exist_ok=True)

files = {
    "en_US-lessac-medium.onnx":
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx",

    "en_US-lessac-medium.onnx.json":
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json",

    "si_LK-ashoka-medium.onnx":
        "https://huggingface.co/unicef/piper-si_LK-ashoka-medium/resolve/main/si_LK-ashoka-medium.onnx",

    "si_LK-ashoka-medium.onnx.json":
        "https://huggingface.co/unicef/piper-si_LK-ashoka-medium/resolve/main/si_LK-ashoka-medium.onnx.json",

    "ta_IN-rasa-female-medium.onnx":
        "https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium/resolve/main/model.onnx",

    "ta_IN-rasa-female-medium.onnx.json":
        "https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium/resolve/main/model.onnx.json",
}

for filename, url in files.items():
    destination = models / filename

    if destination.exists() and destination.stat().st_size > 1000:
        print(f"Already downloaded: {filename}")
        continue

    print(f"Downloading: {filename}")
    try:
        urlretrieve(url, destination)
    except Exception as exc:
        print(f"DOWNLOAD FAILED: {filename}: {exc}")
        sys.exit(1)

    if destination.stat().st_size < 1000:
        raise RuntimeError(f"Invalid model file: {filename}")

print("\nAll six model files downloaded successfully.")
