#CodeExecutor Predictor
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM

# Using CodeT5 again, prompted for execution prediction.
MODEL_NAME = "Salesforce/codet5-small"

try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
    executor = pipeline("text2text-generation", model=model, tokenizer=tokenizer)
except Exception as e:
    print(f"Error loading CodeT5 model for execution prediction: {e}")
    executor = None

def predict(code):
    """
    Predicts the output of a code snippet using a prompted CodeT5 model.
    """
    if not executor:
        return "Execution prediction model could not be loaded. Please check your internet connection and dependencies."

    try:
        prompt = f"What is the output of the following Python code? If it's a function, what would it return for common inputs? {code}"
        truncated_prompt = tokenizer.decode(tokenizer(prompt, max_length=512, truncation=True)['input_ids'])

        result = executor(truncated_prompt, max_length=100)
        return result[0]['generated_text']
    except Exception as e:
        return f"An error occurred during execution prediction: {e}"