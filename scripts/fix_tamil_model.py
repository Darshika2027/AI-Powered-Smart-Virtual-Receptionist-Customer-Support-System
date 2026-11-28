from pathlib import Path
from urllib.request import urlretrieve

folder = Path("models/piper")
folder.mkdir(parents=True, exist_ok=True)

files = {
    "ta_IN-rasa-female-medium.onnx":
        "https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium/resolve/main/ta_IN-rasa_female-medium.onnx",

    "ta_IN-rasa-female-medium.onnx.json":
        "https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium/resolve/main/ta_IN-rasa_female-medium.onnx.json",
}

for name, url in files.items():
    path = folder / name

    if path.exists() and path.stat().st_size > 1000:
        print(f"Already downloaded: {name}")
        continue

    print(f"Downloading: {name}")
    urlretrieve(url, path)

    if path.stat().st_size < 1000:
        raise RuntimeError(f"Invalid file: {name}")

    print(f"SUCCESS: {name}")

print("\nTAMIL MODEL DOWNLOAD COMPLETED")
