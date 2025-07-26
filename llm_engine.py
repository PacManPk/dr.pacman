# llm_engine.py

import os
import requests
from prompts import SYMPTOM_PROMPT_TEMPLATE, QUESTION_PROMPT_TEMPLATE

GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # Set this in your environment
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "mixtral-8x7b-32768"  # You can also use 'llama3-70b-8192'

HEADERS = {
    "Authorization": f"Bearer {GROQ_API_KEY}",
    "Content-Type": "application/json"
}

def query_groq(prompt: str) -> str:
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are a helpful and accurate medical assistant."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    try:
        response = requests.post(GROQ_API_URL, headers=HEADERS, json=payload)
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content'].strip()
    except Exception as e:
        return f"Error: {e}"

def handle_symptoms(symptoms: str) -> str:
    prompt = SYMPTOM_PROMPT_TEMPLATE.format(symptoms=symptoms)
    return query_groq(prompt)

def handle_question(question: str) -> str:
    prompt = QUESTION_PROMPT_TEMPLATE.format(question=question)
    return query_groq(prompt)
