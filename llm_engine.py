from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from prompts import SYMPTOM_PROMPT_TEMPLATE, QUESTION_PROMPT_TEMPLATE

MODEL_NAME = "GEMINI-Lab/MedicalGPT-LLAMA2-7B"

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    device_map="auto"
)

# Create generation pipeline
generator = pipeline("text-generation", model=model, tokenizer=tokenizer)

# Handler functions
def handle_symptoms(symptoms: str) -> str:
    prompt = SYMPTOM_PROMPT_TEMPLATE.format(symptoms=symptoms)
    output = generator(prompt, max_new_tokens=512, do_sample=True)[0]["generated_text"]
    return output[len(prompt):].strip()

def handle_question(question: str) -> str:
    prompt = QUESTION_PROMPT_TEMPLATE.format(question=question)
    output = generator(prompt, max_new_tokens=512, do_sample=True)[0]["generated_text"]
    return output[len(prompt):].strip()
