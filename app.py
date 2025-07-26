import streamlit as st
from groq_api import query_groq
from history import save_interaction, load_history

st.set_page_config(page_title="Health Assistant", layout="centered")

st.title("🩺 AI Health Assistant")

if "history" not in st.session_state:
    st.session_state.history = load_history()

mode = st.radio("Select mode", ["Symptom Checker", "Health Q&A"])

if mode == "Symptom Checker":
    symptoms = st.text_area("Enter your symptoms", placeholder="e.g., headache, fever, sore throat")
    if st.button("Analyze Symptoms"):
        prompt = f"A user reports the following symptoms: {symptoms}. What could be the possible causes and precautions?"
        response = query_groq(prompt)
        st.success(response)
        save_interaction("Symptom Checker", symptoms, response)
        st.session_state.history.append(("Symptom Checker", symptoms, response))

elif mode == "Health Q&A":
    question = st.text_input("Ask your health question")
    if st.button("Get Answer"):
        prompt = f"User's health-related question: {question}. Provide an informative and medically-aligned answer."
        response = query_groq(prompt)
        st.success(response)
        save_interaction("Health Q&A", question, response)
        st.session_state.history.append(("Health Q&A", question, response))

# Show history
with st.expander("📜 Show Previous Interactions"):
    for m, q, r in st.session_state.history[::-1]:
        st.markdown(f"**Mode**: {m}")
        st.markdown(f"**Input**: {q}")
        st.markdown(f"**Response**: {r}")
        st.markdown("---")
