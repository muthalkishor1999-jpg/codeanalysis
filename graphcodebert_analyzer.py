# GraphCodeBERT Analyzer
from transformers import AutoTokenizer, AutoModel
import torch

MODEL_NAME = "microsoft/graphcodebert-base"

try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModel.from_pretrained(MODEL_NAME)
except Exception as e:
    print(f"Error loading GraphCodeBERT model: {e}")
    tokenizer = None
    model = None

def analyze(code):
    """
    Analyzes the code using GraphCodeBERT to generate a semantic embedding.
    """
    if not model or not tokenizer:
        return "GraphCodeBERT model could not be loaded. Please check your internet connection and dependencies."
    try:
        # Tokenize and get embeddings
        inputs = tokenizer(code, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            outputs = model(**inputs)
        
        # We use the embedding of the [CLS] token as the representation of the whole code snippet
        embedding = outputs.last_hidden_state[0, 0, :].numpy()
        return str(embedding)
    except Exception as e:
        return f"An error occurred during GraphCodeBERT analysis: {e}"