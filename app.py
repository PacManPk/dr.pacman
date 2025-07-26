import streamlit as st
from llm_engine import handle_symptoms, handle_question
from storage import save_to_history, load_history

st.set_page_config(page_title="AI Medical Assistant", layout="centered")

st.title("🩺 AI Medical Assistant")
user_id = st.text_input("Enter your User ID", value="user_001")

tab1, tab2, tab3 = st.tabs(["🩻 Symptom Checker", "🧠 Health Q&A", "📜 History"])

with tab1:
    st.subheader("Symptom Checker")
    symptoms = st.text_area("Enter your symptoms")
    if st.button("Check Symptoms"):
        if symptoms:
            with st.spinner("Analyzing symptoms..."):
                response = handle_symptoms(symptoms)
                save_to_history(user_id, f"Symptoms: {symptoms}", response)
                st.text_area("Possible Causes and Precautions", value=response, height=250)
        else:
            st.warning("Please enter symptoms.")

with tab2:
    st.subheader("Ask a Health Question")
    question = st.text_area("Enter your question")
    if st.button("Ask"):
        if question:
            with st.spinner("Thinking..."):
                response = handle_question(question)
                save_to_history(user_id, f"Q: {question}", response)
                st.text_area("Response", value=response, height=250)
        else:
            st.warning("Please enter a question.")

with tab3:
    st.subheader("History")
    if st.button("Load My History"):
        history_text = load_history(user_id)
        st.text_area("Interaction History", value=history_text, height=400)
