import streamlit as st
from streamlit_cookies_manager import EncryptedCookieManager
import uuid
import json
from datetime import datetime
from groq import Groq  # Ensure groq package is installed and configured
import os

# Initialize cookies
cookies = EncryptedCookieManager(
    prefix="health_app", password=os.getenv("COOKIE_SECRET", "my_secret_password")
)
if not cookies.ready():
    st.stop()

# Session ID from cookie
if not cookies.get("user_id"):
    cookies["user_id"] = str(uuid.uuid4())
    cookies["user_name"] = ""
    cookies["user_age"] = "0"
    cookies["user_sex"] = ""

user_id = cookies.get("user_id")
user_name = cookies.get("user_name")
user_age = cookies.get("user_age")
user_sex = cookies.get("user_sex")

# Initialize session history in session state
if "history" not in st.session_state:
    st.session_state.history = []

# Page title
st.title("Health Assistant")

# Collect user info if not already stored
with st.expander("👤 Personal Information", expanded=(not user_name or not user_age or not user_sex)):
    name = st.text_input("Name", value=user_name)
    age = st.number_input("Age", min_value=1, max_value=120, value=int(user_age) if user_age else 25)
    sex = st.selectbox("Sex", ["Male", "Female", "Other"], index=["Male", "Female", "Other"].index(user_sex or "Male"))

    if st.button("Save Information"):
        cookies["user_name"] = str(name)
        cookies["user_age"] = str(age)
        cookies["user_sex"] = str(sex)
        st.success("Information saved. You can now enter your symptoms.")

# User input
st.subheader("📝 Describe Your Symptoms")
symptoms = st.text_area("Enter your symptoms (e.g., fever, sore throat, headache):")

if st.button("Diagnose"):
    if not symptoms:
        st.warning("Please enter your symptoms.")
    else:
        prompt = (
            f"You are a medical assistant. A user named {name}, age {age}, sex {sex} reports the following symptoms:\n"
            f"{symptoms}\n"
            f"Please provide:\n1. Possible causes\n2. Recommended precautions."
        )

        # Call Groq API (assumes GROQ_API_KEY and model is correctly configured)
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {"role": "system", "content": "You are a helpful medical assistant."},
                {"role": "user", "content": prompt}
            ]
        )

        diagnosis = response.choices[0].message.content.strip()
        st.markdown("### 🧾 Diagnosis")
        st.write(diagnosis)

        # Extract keywords (basic method)
        keywords = ", ".join(sym.strip() for sym in symptoms.split(",")[:4])

        # Save to session history
        st.session_state.history.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "symptoms": keywords,
            "diagnosis": diagnosis
        })

# Display history
if st.session_state.history:
    st.markdown("### 📜 Previous History")
    for i, item in reversed(list(enumerate(st.session_state.history))):
        with st.expander(f"{item['timestamp']} | Symptoms: {item['symptoms']}"):
            st.write(item["diagnosis"])
else:
    st.info("No previous history found.")
