import requests
import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {GROQ_API_KEY}",
    "Content-Type": "application/json"
}
data = {
    "model": "mixtral-8x7b-32768",
    "messages": [
        {"role": "system", "content": "You are a helpful medical assistant."},
        {"role": "user", "content": "What are the causes of shortness of breath and cough?"}
    ],
    "temperature": 0.7
}

response = requests.post(url, headers=headers, json=data)
print(response.status_code)
print(response.json())
