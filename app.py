import streamlit as st
from datetime import datetime
from streamlit_cookies_manager import EncryptedCookieManager
from uuid import uuid4
import hashlib

# Ensure secret is set
cookies = EncryptedCookieManager(prefix="health_app_", password="your_cookie_secret_here")
if not cookies.ready():
    st.stop()

# Generate or retrieve session ID
user_id = cookies.get("user_id")
if not user_id:
    user_id = hashlib.sha256(str(uuid4()).encode()).hexdigest()
    cookies["user_id"] = user_id

# Retrieve saved details
user_name = cookies.get("user_name")
user_gender = cookies.get("user_gender")
user_age = cookies.get("user_age")

st.title("🩺 AI Health Assistant")

# User Info Form
with st.expander("👤 User Information", expanded=not all([user_name, user_gender, user_age])):
    name = st.text_input("Name", value=user_name or "")
    gender = st.selectbox("Gender", ["Male", "Female", "Other"], index=["Male", "Female", "Other"].index(user_gender) if user_gender else 0)

    # Safe age default
    default_age = int(user_age) if user_age and user_age.isdigit() and 1 <= int(user_age) <= 120 else 25
    age = st.number_input("Age", min_value=1, max_value=120, value=default_age)

    if st.button("Save Info"):
        cookies["user_name"] = name
        cookies["user_gender"] = gender
        cookies["user_age"] = str(age)
        st.success("User info saved!")

# Session storage for history
if "history" not in st.session_state:
    st.session_state.history = []

st.markdown("---")
st.subheader("📝 Describe your symptoms:")

user_input = st.text_area("Enter symptoms", height=100)

if st.button("Diagnose"):
    if not user_input.strip():
        st.warning("Please enter some symptoms.")
    else:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Simulated diagnosis result
        diagnosis = f"Based on symptoms, possible cause: 'Common cold' or 'Flu'. Please consult a doctor for confirmation."

        # Extract keywords (simple placeholder logic)
        keywords = ", ".join(user_input.lower().replace('.', '').replace(',', '').split()[:5])

        st.session_state.history.append({
            "timestamp": now,
            "symptoms": keywords,
            "diagnosis": diagnosis
        })

        st.success("✅ Diagnosis complete!")
        st.write(diagnosis)

st.markdown("---")
st.subheader("📚 Previous History")

if not st.session_state.history:
    st.info("No previous history available.")
else:
    for idx, entry in reversed(list(enumerate(st.session_state.history))):
        with st.expander(f"{entry['timestamp']} | Symptoms: {entry['symptoms']}"):
            st.write(entry["diagnosis"])
