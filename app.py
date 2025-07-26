from dotenv import load_dotenv
import os
import streamlit as st
from groq import Groq
from database import get_symptoms, get_disease_info
from user_management import show_user_management, save_history_if_logged_in

# Load environment variables from .env.local
load_dotenv(dotenv_path=".env.local")

# Initialize Groq client
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Setting page configuration
st.set_page_config(page_title="MediBot", page_icon="🏥", layout="wide")

# Displaying disclaimer
st.markdown("""
    **Disclaimer**: This app provides preliminary health information based on symptoms and AI analysis. It is not a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider for any health concerns.
""")

# Showing user management in sidebar
show_user_management()

# Main app layout
st.title("MediBot - Health Assistant")

# Symptom selection
st.header("Enter Your Symptoms")
symptoms = get_symptoms()
selected_symptoms = st.multiselect("Select your symptoms:", symptoms)

if st.button("Diagnose"):
    if not selected_symptoms:
        st.error("Please select at least one symptom.")
    else:
        diseases = get_disease_info(selected_symptoms)
        if diseases:
            st.header("Possible Causes and Precautions")
            for disease, description, precautions in diseases:
                st.subheader(disease)
                st.write(f"**Description**: {description}")
                st.write("**Precautions**:")
                for precaution in precautions:
                    if precaution:
                        st.write(f"- {precaution}")
                st.markdown("---")
            
            # Save to history if user is logged in
            predicted_diseases = ", ".join([d[0] for d in diseases])
            save_history_if_logged_in(", ".join(selected_symptoms), predicted_diseases)
        else:
            st.warning("No matching diseases found. Try different symptoms or consult a doctor.")

# Health question section
st.header("Ask a Health Question")
user_question = st.text_area("Enter your health-related question:")
if st.button("Ask"):
    if user_question:
        try:
            response = groq_client.chat.completions.create(
                model="mixtral-8x7b-32768",
                messages=[
                    {"role": "system", "content": "You are a medical assistant. Provide accurate and helpful health information, but always recommend consulting a doctor for professional advice."},
                    {"role": "user", "content": user_question}
                ],
                max_tokens=500
            )
            st.write("**Response**:")
            st.markdown(response.choices[0].message.content)
            
            # Save to history if user is logged in
            if st.session_state.get("user_id"):
                save_history_if_logged_in(f"Question: {user_question}", response.choices[0].message.content)
        except Exception as e:
            st.error(f"Error processing your question: {str(e)}")
    else:
        st.error("Please enter a question.")

# Footer
st.markdown("---")
st.write("Developed by Pacman. Powered by AI.")