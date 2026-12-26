
from huggingface_hub import snapshot_download
import os

MODEL_ID = "facebook/nllb-200-distilled-600M"

print("=" * 60)
print("Downloading NLLB-200 Translation Model")
print("=" * 60)

try:
    model_path = snapshot_download(
        repo_id=MODEL_ID,
        revision="main"
    )

    print("\nModel downloaded successfully!")
    print("Model location:", model_path)

    print("\nChecking downloaded files...")

    required_files = [
        "config.json",
        "pytorch_model.bin",
        "sentencepiece.bpe.model",
        "tokenizer.json",
        "tokenizer_config.json"
    ]

    missing_files = []

    for file in required_files:

        file_path = os.path.join(model_path, file)

        if os.path.isfile(file_path):
            print(f"[OK] {file}")
        else:
            print(f"[MISSING] {file}")
            missing_files.append(file)

    if missing_files:
        raise RuntimeError(
            f"Missing model files: {missing_files}"
        )

    print("\nAll required model files are present!")

except Exception as e:
    print("\nModel download failed!")
    print("Error:", e)
    raise
