"""Module 4: QLoRA fine-tuning of Qwen2.5-1.5B-Instruct for offline digital-literacy camps.
Configured for NVIDIA RTX 4050 Laptop GPU (6 GB VRAM).
"""

import shutil
from datetime import datetime
from pathlib import Path

import torch
from datasets import load_dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer

from build_qa_dataset import DATA_DIR, build_datasets

BASE_DIR = Path(__file__).resolve().parent
MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
ADAPTER_DIR = BASE_DIR / "m4_banking_adapter"


def train():
    if not (DATA_DIR / "banking_qa.json").exists():
        build_datasets()

    # Preserve existing checkpoint with timestamped backup before overwriting
    if ADAPTER_DIR.exists():
        backup = BASE_DIR / f"m4_banking_adapter_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copytree(ADAPTER_DIR, backup)
        print(f"Backed up existing adapter to {backup}")

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float32,
        bnb_4bit_use_double_quant=True,
    )

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=bnb_config,
        torch_dtype=torch.float32,
        device_map="auto",
    )
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    tokenizer.pad_token = tokenizer.eos_token

    peft_config = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )

    dataset = load_dataset("json", data_files=str(DATA_DIR / "banking_qa.json"))

    def format_prompts(example):
        texts = []
        for inst, inp, out in zip(example["instruction"], example["input"], example["output"]):
            texts.append(
                f"<|im_start|>system\n{inst}<|im_end|>\n"
                f"<|im_start|>user\n{inp}<|im_end|>\n"
                f"<|im_start|>assistant\n{out}<|im_end|>"
            )
        return {"text": texts}

    formatted = dataset.map(format_prompts, batched=True)

    training_args = SFTConfig(
        output_dir=str(BASE_DIR / "local_output"),
        dataset_text_field="text",
        max_length=512,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        num_train_epochs=6,
        fp16=False,
        bf16=False,
        logging_steps=1,
        save_strategy="epoch",
    )

    trainer = SFTTrainer(
        model=model,
        train_dataset=formatted["train"],
        peft_config=peft_config,
        args=training_args,
    )
    trainer.train()

    trainer.model.save_pretrained(str(ADAPTER_DIR))
    tokenizer.save_pretrained(str(ADAPTER_DIR))
    print(f"QLoRA adapter saved to {ADAPTER_DIR}")


if __name__ == "__main__":
    train()
