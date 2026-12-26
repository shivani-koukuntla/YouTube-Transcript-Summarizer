
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM
)

MODEL_ID = "facebook/nllb-200-distilled-600M"

print("Loading tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_ID,
    local_files_only=True
)

print("Loading translation model...")

model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL_ID,
    local_files_only=True
)

model.eval()

print("Model loaded successfully!")

# Italian -> English
tokenizer.src_lang = "ita_Latn"

text = "Ciao, come stai oggi?"

inputs = tokenizer(
    text,
    return_tensors="pt"
)

with torch.no_grad():

    output = model.generate(
        **inputs,
        forced_bos_token_id=tokenizer.convert_tokens_to_ids(
            "eng_Latn"
        ),
        max_new_tokens=100
    )

translation = tokenizer.batch_decode(
    output,
    skip_special_tokens=True
)

print("\nOriginal:", text)
print("Translation:", translation[0])
