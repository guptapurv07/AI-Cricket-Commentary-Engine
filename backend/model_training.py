import os
import pandas as pd
import torch
from torch.utils.data import Dataset
from transformers import T5Tokenizer, T5ForConditionalGeneration, Trainer, TrainingArguments

class CricketCommentaryDataset(Dataset):
    def __init__(self, csv_path, tokenizer, max_input_len=128, max_output_len=64):
        self.df = pd.read_csv(csv_path)
        self.tokenizer = tokenizer
        self.max_input_len = max_input_len
        self.max_output_len = max_output_len

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        input_text = str(row['llm_input_prompt'])
        target_text = str(row['commentary_output'])

        # Tokenize inputs
        input_tokenized = self.tokenizer(
            input_text, 
            max_length=self.max_input_len, 
            padding="max_length", 
            truncation=True, 
            return_tensors="pt"
        )
        
        # Tokenize targets
        target_tokenized = self.tokenizer(
            target_text, 
            max_length=self.max_output_len, 
            padding="max_length", 
            truncation=True, 
            return_tensors="pt"
        )

        labels = target_tokenized["input_ids"].squeeze(0)
        # Replace padding token id with -100 so cross-entropy loss ignores it
        labels[labels == self.tokenizer.pad_token_id] = -100

        return {
            "input_ids": input_tokenized["input_ids"].squeeze(0),
            "attention_mask": input_tokenized["attention_mask"].squeeze(0),
            "labels": labels
            }

def train_model():
    # Setup paths relative to script location
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "data", "processed", "final_train_dataset.csv")
    output_model_dir = os.path.join(base_dir, "backend", "saved_model")

    print("🚀 Initializing T5-Small Tokenizer and Model...")
    model_name = "t5-small"
    tokenizer = T5Tokenizer.from_pretrained(model_name, legacy=False)
    model = T5ForConditionalGeneration.from_pretrained(model_name)

    # Detect compute device (CUDA / MPS for Mac / CPU)
    if torch.cuda.is_available():
        device = "cuda"
    elif torch.backends.mps.is_available():
        device = "mps"
    else:
        device = "cpu"
    print(f"🖥️ Using device accelerator: {device.upper()}")
    model.to(device)

    print("📊 Loading and tokenizing processed match dataset...")
    dataset = CricketCommentaryDataset(data_path, tokenizer)

    # Set up basic fine-tuning parameters optimized for rapid execution
    training_args = TrainingArguments(
        output_dir="./results",
        num_train_epochs=3,
        per_device_train_batch_size=2,
        logging_steps=1,
        save_strategy="no",
        learning_rate=5e-5,
        weight_decay=0.01,
        use_cpu=(device == "cpu")
    )

    print("🏋️ Starting fine-tuning loop...")
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
    )

    trainer.train()

    # Save the fine-tuned model weights and tokenizer for API streaming
    print(f"💾 Saving model to {output_model_dir}...")
    model.save_pretrained(output_model_dir)
    tokenizer.save_pretrained(output_model_dir)
    print("✅ Model training complete and saved successfully!")

if __name__ == "__main__":
    train_model()