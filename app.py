import streamlit as st
import uuid
from datetime import datetime
from groq_api import query_groq
from history import save_interaction, load_history
from streamlit_cookies_manager import EncryptedCookieManager

# --- COOKIE MANAGER ---
cookies = EncryptedCookieManager(
    prefix="health_app_",
    password="replace_this_with_a_random_very_long_key"
)
if not cookies.ready():
    st.stop()

# --- INITIALIZATION ---
# User ID
if "user_id" not in st.session_state:
    user_id = cookies.get("user_id")
    if not user_id:
        user_id = str(uuid.uuid4())
        cookies["user_id"] = user_id
    st.session_state.user_id = user_id

# User Info (name, age, gender)
defaults = {"user_name": "", "user_age": 30, "user_gender": "Male"}
for key, default in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = cookies.get(key) or default

# Load history
if "history" not in st.session_state:
    st.session_state.history = load_history(st.session_state.user_id)

# --- PAGE LAYOUT ---
st.set_page_config(page_title="Health Assistant", layout="centered")
st.title("🩺 AI Health Assistant")

# Sidebar: user info
with st.sidebar:
    st.header("👤 Your Info")
    name = st.text_input("Name", st.session_state.user_name)
    age = st.number_input("Age", 10, 120, value=st.session_state.user_age)
    gender = st.selectbox("Gender", ["Male", "Female", "Other"], index=["Male", "Female", "Other"].index(st.session_state.user_gender))

    # Save to cookies and session state
    if name != st.session_state.user_name:
        st.session_state.user_name = name
        cookies["user_name"] = name
    if age != st.session_state.user_age:
        st.session_state.user_age = age
        cookies["user_age"] = age
    if gender != st.session_state.user_gender:
        st.session_state.user_gender = gender
        cookies["user_gender"] = gender

cookies.save()

# --- MAIN FUNCTIONALITY ---
mode = st.radio("Select mode", ["Symptom Checker", "Health Q&A"])

def extract_keywords(symptoms: str) -> str:
    prompt = f"Extract the main symptoms from this text as comma-separated keywords: {symptoms}"
    keywords = query_groq(prompt)
    return keywords.strip().strip(".,").lower()

if mode == "Symptom Checker":
    symptoms = st.text_area("Enter your symptoms", placeholder="e.g., headache, fever, sore throat")
    if st.button("Analyze Symptoms"):
        dt = datetime.now().strftime("%Y-%m-%d %H:%M")
        keywords = extract_keywords(symptoms)
        prompt = (
            f"A user named {st.session_state.user_name} (Age: {st.session_state.user_age}, "
            f"Gender: {st.session_state.user_gender}) reports: {symptoms}. "
            "List possible causes and precautions."
        )
        response = query_groq(prompt)
        st.success(response)

        entry = {
            "mode": "Symptom Checker",
            "datetime": dt,
            "query": symptoms,
            "keywords": keywords,
            "response": response
        }
        save_interaction(st.session_state.user_id, entry)
        st.session_state.history.append(entry)

elif mode == "Health Q&A":
    question = st.text_input("Ask your health question")
    if st.button("Get Answer"):
        dt = datetime.now().strftime("%Y-%m-%d %H:%M")
        prompt = (
            f"User named {st.session_state.user_name} (Age: {st.session_state.user_age}, "
            f"Gender: {st.session_state.user_gender}) asked: {question}"
        )
        response = query_groq(prompt)
        st.success(response)

        entry = {
            "mode": "Health Q&A",
            "datetime": dt,
            "query": question,
            "keywords": "",
            "response": response
        }
        save_interaction(st.session_state.user_id, entry)
        st.session_state.history.append(entry)

# --- HISTORY + DOWNLOAD ---
def format_history_txt(history):
    lines = []
    for entry in history:
        lines.append(f"Mode: {entry['mode']}")
        lines.append(f"DateTime: {entry['datetime']}")
        if entry['mode'] == "Symptom Checker":
            lines.append(f"Symptoms: {entry['query']}")
            lines.append(f"Keywords: {entry['keywords']}")
        else:
            lines.append(f"Question: {entry['query']}")
        lines.append("Response:")
        lines.append(entry["response"])
        lines.append("-" * 50)
    return "\n".join(lines)

with st.expander("📜 Show Previous Interactions"):
    if st.session_state.history:
        for entry in st.session_state.history[::-1]:
            if entry["mode"] == "Symptom Checker":
                title = f"{entry['datetime']} | Symptoms: {entry['keywords']}"
            else:
                title = f"{entry['datetime']} | Question: {entry['query'][:50]}"
            with st.expander(title):
                st.markdown("**Diagnosis / Answer:**")
                st.write(entry["response"])

        st.download_button(
            label="📄 Download My History",
            data=format_history_txt(st.session_state.history),
            file_name="my_health_history.txt",
            mime="text/plain"
        )
    else:
        st.info("No history found.")

# --- DISCLAIMER ---
st.markdown("---")
st.markdown(
    "ℹ️ **Disclaimer:** This tool is an AI-powered assistant and does not replace professional medical advice. "
    "Always consult a qualified healthcare provider for serious concerns or emergencies."
)
