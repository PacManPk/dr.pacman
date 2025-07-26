from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
import torch
from prompts import SYMPTOM_PROMPT_TEMPLATE, QUESTION_PROMPT_TEMPLATE

MODEL_NAME = "Imran100/ClinicalGPT"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)

generator = pipeline("text-generation", model=model, tokenizer=tokenizer)

def handle_symptoms(symptoms: str) -> str:
    prompt = SYMPTOM_PROMPT_TEMPLATE.format(symptoms=symptoms)
    result = generator(prompt, max_new_tokens=256, do_sample=True)[0]["generated_text"]
    return result[len(prompt):].strip()

def handle_question(question: str) -> str:
    prompt = QUESTION_PROMPT_TEMPLATE.format(question=question)
    result = generator(prompt, max_new_tokens=256, do_sample=True)[0]["generated_text"]
    return result[len(prompt):].strip()
