# llm_engine.py

import os
import requests

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def call_groq(prompt: str, model: str = "mixtral-8x7b-32768") -> str:
    if not GROQ_API_KEY:
        return "Groq API key not found. Set GROQ_API_KEY environment variable."

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful health assistant."},
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=data)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error calling Groq API: {e}"

def handle_symptoms(symptoms_text: str) -> str:
    prompt = f"I have the following symptoms: {symptoms_text}. What could be the possible causes and precautions?"
    return call_groq(prompt)

def handle_question(question_text: str) -> str:
    prompt = f"{question_text}"
    return call_groq(prompt)
