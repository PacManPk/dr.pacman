# app.py

import streamlit as st
from llm_engine import handle_symptoms, handle_question

st.set_page_config(page_title="Health Assistant", layout="centered")

st.title("🩺 Health Assistant")

mode = st.radio("Choose Mode", ["Symptom Checker", "Ask a Question"])

if mode == "Symptom Checker":
    symptoms = st.text_area("Describe your symptoms")
    if st.button("Analyze Symptoms"):
        with st.spinner("Analyzing..."):
            result = handle_symptoms(symptoms)
        st.success("Analysis Complete")
        st.markdown(result)

else:
    question = st.text_input("Ask a health-related question")
    if st.button("Get Answer"):
        with st.spinner("Thinking..."):
            result = handle_question(question)
        st.success("Answer Ready")
        st.markdown(result)
