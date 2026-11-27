from pathlib import Path

import yaml
import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM
)

from peft import PeftModel

from specter.controller import (
    load_system_instructions
)


def load_engine():

    config = yaml.safe_load(
        Path("config.yaml").read_text(
            encoding="utf-8"
        )
    )

    base_model = config["model"]["base"]

    adapter_path = Path(
        config["training"]["output_dir"]
    )

    tokenizer = AutoTokenizer.from_pretrained(
        base_model
    )

    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        device_map="auto"
    )

    if adapter_path.exists():

        model = PeftModel.from_pretrained(
            model,
            adapter_path
        )

        tokenizer = AutoTokenizer.from_pretrained(
            adapter_path
        )

    model.eval()

    return model, tokenizer, config


@torch.inference_mode()
def respond(
    model,
    tokenizer,
    prompt,
    history=None,
    system_text=None,
    max_new_tokens=512,
    temperature=0.7,
    top_p=0.9
):

    messages = [
        {
            "role": "system",
            "content": system_text or load_system_instructions()
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": prompt
    })

    input_ids = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt"
    ).to(model.device)

    output = model.generate(
        input_ids,
        max_new_tokens=max_new_tokens,
        do_sample=temperature > 0,
        temperature=max(temperature, 0.01),
        top_p=top_p,
        pad_token_id=tokenizer.eos_token_id
    )

    new_tokens = output[
        0,
        input_ids.shape[-1]:
    ]

    response = tokenizer.decode(
        new_tokens,
        skip_special_tokens=True
    )

    return response.strip()
