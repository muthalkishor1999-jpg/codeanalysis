from transformers import pipeline, RobertaTokenizer, T5ForConditionalGeneration

# Using a CodeT5 model which is well-suited for summarization
MODEL_NAME = "Salesforce/codet5-small"

try:
    tokenizer = RobertaTokenizer.from_pretrained(MODEL_NAME)
    model = T5ForConditionalGeneration.from_pretrained(MODEL_NAME)
    summarizer = pipeline("text2text-generation", model=model, tokenizer=tokenizer)
except Exception as e:
    print(f"Error loading CodeT5 model for summarization: {e}")
    summarizer = None

def summarize(code):
    """
    Generates a natural language summary of the given code using CodeT5.
    """
    if not summarizer:
        return "Summarization model could not be loaded. Please check your internet connection and dependencies."
    try:
        # Prepending a task-specific prefix as recommended for T5 models
        prompt = f"summarize python: {code}"
        # Truncate the code to avoid exceeding model's max token limit
        truncated_code = tokenizer.decode(tokenizer(prompt, max_length=512, truncation=True)['input_ids'])
        
        result = summarizer(truncated_code, max_length=100, min_length=10)
        return result[0]['generated_text']
    except Exception as e:
        return f"An error occurred during summarization: {e}"