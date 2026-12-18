
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_PATH = "./models/qwen"

_tokenizer = None
_model = None


# --------------------------------------------------
# LOAD QWEN MODEL
# --------------------------------------------------

def load_qwen():
    global _tokenizer, _model

    if _model is not None:
        return

    print("Loading Qwen3...")

    _tokenizer = AutoTokenizer.from_pretrained(
        MODEL_PATH,
        local_files_only=True
    )

    _model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        dtype=torch.float32,
        low_cpu_mem_usage=True,
        local_files_only=True
    )

    _model.eval()

    print("Qwen3 loaded successfully!")


# --------------------------------------------------
# GENERATE INSIGHT SUMMARY
# --------------------------------------------------

def generate_insight(prompt: str) -> str:

    load_qwen()

    messages = [
        {
            "role": "system",
            "content": (
                "You are an email intelligence analyst. "
                "Use only supplied evidence. Never invent facts, "
                "numbers, customer intentions, or trends. "
                "Clearly distinguish evidence from interpretation."
            )
        },
        {
            "role": "user",
            "content": prompt
        }
    ]

    # Convert chat messages into model inputs.
    inputs = _tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        enable_thinking=False,
        return_tensors="pt",
        return_dict=True
    )

    # Move tensors to the model device.
    inputs = {
        key: value.to(_model.device)
        for key, value in inputs.items()
        if isinstance(value, torch.Tensor)
    }

    # Generate response.
    with torch.inference_mode():

        outputs = _model.generate(
            **inputs,
            max_new_tokens=150,
            do_sample=False,
            pad_token_id=_tokenizer.eos_token_id
        )

    # Extract only newly generated tokens.
    input_length = inputs["input_ids"].shape[1]

    new_tokens = outputs[0][input_length:]

    # Decode generated response.
    summary = _tokenizer.decode(
        new_tokens,
        skip_special_tokens=True
    ).strip()

    return summary


# --------------------------------------------------
# DIRECT TEST
# --------------------------------------------------

if __name__ == "__main__":

    prompt = """
    Five customers requested enterprise pricing.
    Three requested product demonstrations.
    Two raised concerns about implementation time.

    Summarize these observations without inventing conclusions.
    """

    result = generate_insight(prompt)

    print("\n========== QWEN SUMMARY ==========")
    print(result)
