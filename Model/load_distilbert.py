# download_distilbert.py
from transformers import AutoTokenizer, AutoModelForSequenceClassification

# Model checkpoint (GoEmotions-style). You can change this later.
MODEL_NAME = "bhadresh-savani/distilbert-base-uncased-emotion"

save_dir = "Model/distilbert_emotion"

def main():
    print("Downloading tokenizer and model. This will happen only once...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
    tokenizer.save_pretrained(save_dir)
    model.save_pretrained(save_dir)
    print("Saved model & tokenizer to", save_dir)

if __name__ == "__main__":
    main()
