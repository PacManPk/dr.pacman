import json
import os

def get_user_history_file(user_id: str) -> str:
    return f"user_history_{user_id}.json"

def save_interaction(user_id: str, entry: dict):
    history = load_history(user_id)
    history.append(entry)
    with open(get_user_history_file(user_id), "w") as f:
        json.dump(history, f)

def load_history(user_id: str):
    file = get_user_history_file(user_id)
    if not os.path.exists(file):
        return []
    try:
        with open(file, "r") as f:
            return json.load(f)
    except Exception:
        return []
