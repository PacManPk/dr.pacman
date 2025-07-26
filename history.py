import json
import os

HISTORY_FILE = "user_history.json"

def save_interaction(mode: str, query: str, response: str):
    data = {"mode": mode, "query": query, "response": response}
    history = load_history()
    history.append((mode, query, response))
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f)

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []
