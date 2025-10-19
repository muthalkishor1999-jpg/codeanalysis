#UniXcoder Processor
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_NAME = "microsoft/unixcoder-base"

try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
except Exception as e:
    print(f"Error loading UniXcoder model: {e}")
    tokenizer = None
    model = None

def complete(code):
    """
    Uses UniXcoder to provide a code completion suggestion.
    """
    if not model or not tokenizer:
        return "UniXcoder model could not be loaded. Please check your internet connection and dependencies."
    try:
        inputs = tokenizer(code, return_tensors="pt", truncation=True, max_length=1024)
        
        # Generate completion
        outputs = model.generate(**inputs, max_new_tokens=64)
        completion = tokenizer.decode(outputs[0], skip_special_tokens=True)
        return completion
    except Exception as e:
        return f"An error occurred during code completion: {e}"
