from pathlib import Path

import yaml
import torch

from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM
)

from peft import (
    LoraConfig,
    prepare_model_for_kbit_training
)

from trl import SFTTrainer, SFTConfig


def main():

    config = yaml.safe_load(
        Path("config.yaml").read_text(
            encoding="utf-8"
        )
    )

    model_config = config["model"]
    training_config = config["training"]

    base_model = model_config["base"]

    tokenizer = AutoTokenizer.from_pretrained(
        base_model
    )

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    use_4bit = (
        model_config["load_in_4bit"]
        and torch.cuda.is_available()
    )

    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        device_map="auto",
        load_in_4bit=use_4bit
    )

    if use_4bit:
        model = prepare_model_for_kbit_training(
            model
        )

    dataset = load_dataset(
        "json",
        data_files="data/raw/instructions.jsonl",
        split="train"
    )

    def format_example(example):

        text = tokenizer.apply_chat_template(
            example["messages"],
            tokenize=False,
            add_generation_prompt=False
        )

        return {"text": text}

    dataset = dataset.map(
        format_example
    )

    lora_config = LoraConfig(
        r=training_config["lora_rank"],
        lora_alpha=training_config["lora_alpha"],
        lora_dropout=training_config["lora_dropout"],
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj"
        ]
    )

    trainer_config = SFTConfig(
        output_dir=training_config["output_dir"],
        num_train_epochs=training_config["epochs"],
        per_device_train_batch_size=training_config["batch_size"],
        gradient_accumulation_steps=training_config["gradient_accumulation"],
        learning_rate=training_config["learning_rate"],
        logging_steps=5,
        save_strategy="epoch",
        max_length=model_config["max_seq_length"],
        report_to="none",
        dataset_text_field="text"
    )

    trainer = SFTTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=dataset,
        args=trainer_config,
        peft_config=lora_config
    )

    trainer.train()

    trainer.save_model(
        training_config["output_dir"]
    )

    tokenizer.save_pretrained(
        training_config["output_dir"]
    )

    print(
        "Training complete. Adapter saved."
    )


if __name__ == "__main__":
    main()
