import os
import json
from datetime import datetime

HISTORY_FILE = "history/user_sessions.json"

def save_to_history(user_id: str, input_text: str, response: str):
    os.makedirs("history", exist_ok=True)
    history = load_full_history()
    entry = {
        "timestamp": datetime.now().isoformat(),
        "input": input_text,
        "response": response
    }
    history.setdefault(user_id, []).append(entry)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

def load_history(user_id: str) -> str:
    history = load_full_history()
    entries = history.get(user_id, [])
    if not entries:
        return "No history found."
    return "\n\n".join([f"{e['timestamp']}\n> {e['input']}\n{e['response']}" for e in entries])

def load_full_history() -> dict:
    if not os.path.exists(HISTORY_FILE):
        return {}
    try:
        with open(HISTORY_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                return {}
            return json.loads(content)
    except json.JSONDecodeError:
        return {}
