# model_loader.py

import os
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import torch.nn.functional as F

# Path to local model folder
MODEL_DIR = os.path.join(os.path.dirname(__file__), "distilbert_emotion")
# Fallback remote model name (in case local files missing)
REMOTE_CHECKPOINT = "bhadresh-savani/distilbert-base-uncased-emotion"

class EmotionModel:
    def __init__(self, model_dir=MODEL_DIR):
        # Load from local dir if exists, otherwise download
        if os.path.isdir(model_dir) and os.path.exists(os.path.join(model_dir, "config.json")):
            checkpoint = model_dir
        else:
            checkpoint = REMOTE_CHECKPOINT

        # Load tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(checkpoint)
        self.model = AutoModelForSequenceClassification.from_pretrained(checkpoint)

        # Labels for 6 emotions
        self.labels = ["sadness", "joy", "love", "anger", "fear", "surprise"]

        # Device (CPU)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()

    def predict_emotions(self, text, top_k=3):
        if not isinstance(text, str) or len(text.strip()) == 0:
            return []

        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, padding=True).to(self.device)

        with torch.no_grad():
            logits = self.model(**inputs).logits
            probs = F.softmax(logits, dim=-1).cpu().numpy()[0]

        # Get top emotions
        top_indices = probs.argsort()[::-1][:top_k]
        results = [(self.labels[i], float(probs[i])) for i in top_indices]
        return results

# Quick test when running directly
if __name__ == "__main__":
    model = EmotionModel()
    sample_text = "I felt stressed but hopeful today."
    print(model.predict_emotions(sample_text, top_k=3))
