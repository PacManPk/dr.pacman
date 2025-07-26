from dotenv import load_dotenv
import os
import streamlit as st
from groq import Groq
from database import get_symptoms, get_disease_info, get_user_history
from user_management import show_user_management, save_history_if_logged_in
from utils import extract_keyword

# Load environment variables from .env.local
load_dotenv(dotenv_path=".env.local")

# Initialize Groq client
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Set page configuration first
st.set_page_config(page_title="MediBot", page_icon="🏥", layout="wide")

# Custom CSS for UI improvements
st.markdown("""
    <style>
    .stApp { background-color: #f0f4f8; }
    .stButton>button { 
        background-color: #007bff; 
        color: white; 
        border-radius: 8px; 
        padding: 10px 20px;
        font-weight: bold;
    }
    .stButton>button:hover { 
        background-color: #0056b3; 
    }
    .stTextInput>div>input, .stDateInput>div>input { 
        border-radius: 8px; 
        border: 1px solid #ced4da;
    }
    .stExpander { 
        border: 1px solid #dee2e6; 
        border-radius: 8px; 
        margin-bottom: 10px;
    }
    .sidebar .sidebar-content { 
        background-color: #ffffff; 
        padding: 20px; 
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    h1, h2, h3 { color: #2c3e50; }
    </style>
""", unsafe_allow_html=True)

# Displaying disclaimer
with st.container():
    st.markdown("<div style='background-color: #ffecd9; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>"
                "<strong>Disclaimer</strong>: This app provides preliminary health information based on symptoms and AI analysis. "
                "It is not a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider."
                "</div>", unsafe_allow_html=True)

# Showing user management in sidebar
show_user_management()

# Main app layout
st.title("MediBot - Your Health Assistant 🩺")

# Create tabs for different sections
tab1, tab2, tab3 = st.tabs(["Diagnose", "Ask Question", "History"])

with tab1:
    st.header("Enter Your Symptoms")
    try:
        symptoms = get_symptoms()
        if not symptoms:
            st.error("No symptoms loaded from database. Please check database connection and ensure mb_symptoms table is populated.")
            st.markdown("**Debugging Tips**: Verify DB_CONNECT in .env.local, ensure Neon DB is accessible, and check mb_symptoms table.")
        else:
            st.success(f"Loaded {len(symptoms)} symptoms from database.")
        selected_symptoms = st.multiselect("Select your symptoms:", symptoms, help="Choose one or more symptoms you are experiencing.")
    except Exception as e:
        st.error(f"Error loading symptoms: {str(e)}")
        st.markdown("**Debugging Tips**: Check terminal logs for detailed errors, verify DB_CONNECT, and ensure mb_symptoms table exists.")

    if st.button("Diagnose", key="diagnose_button"):
        if not selected_symptoms:
            st.error("Please select at least one symptom.")
        else:
            try:
                diseases = get_disease_info(selected_symptoms)
                if diseases:
                    st.header("Possible Causes and Precautions")
                    for disease, description, precautions in diseases:
                        with st.expander(disease):
                            st.write(f"**Description**: {description}")
                            st.write("**Precautions**:")
                            for precaution in precautions:
                                if precaution:
                                    st.write(f"- {precaution}")
                    
                    # Save to history if user is logged in
                    predicted_diseases = ", ".join([d[0] for d in diseases])
                    save_history_if_logged_in(", ".join(selected_symptoms), predicted_diseases)
                else:
                    st.warning("No matching diseases found. Try different symptoms or consult a doctor.")
                    st.markdown("**Debugging Tips**: Ensure mb_disease_symptoms table has mappings for selected symptoms.")
            except Exception as e:
                st.error(f"Error fetching disease info: {str(e)}")
                st.markdown("**Debugging Tips**: Check terminal logs for detailed errors and verify mb_diseases/mb_disease_symptoms tables.")

with tab2:
    st.header("Ask a Health Question")
    user_question = st.text_area("Enter your health-related question:", help="Type your question here, e.g., 'What causes headaches?'")
    if st.button("Ask", key="ask_button"):
        if user_question:
            try:
                response = groq_client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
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

with tab3:
    st.header("Your History 📜")
    if st.session_state.get("user_id"):
        try:
            history = get_user_history(st.session_state.user_id)
            if history:
                for entry in history:
                    history_id, symptoms, predicted_diseases, query_timestamp = entry
                    # Extract keyword from question or predicted diseases
                    keyword = extract_keyword(symptoms if symptoms.startswith("Question: ") else predicted_diseases)
                    with st.expander(f"{query_timestamp.strftime('%Y-%m-%d %H:%M:%S')} | {keyword}"):
                        if symptoms.startswith("Question: "):
                            st.write(f"**Question**: {symptoms[10:]}")  # Remove "Question: " for display
                            st.write(f"**Response**: {predicted_diseases}")
                        else:
                            st.write(f"**Symptoms**: {symptoms}")
                            st.write(f"**Predicted Diseases**: {predicted_diseases}")
            else:
                st.info("No history found.")
        except Exception as e:
            st.error(f"Error fetching history: {str(e)}")
            st.markdown("**Debugging Tips**: Check terminal logs and ensure mb_history table is accessible.")
    else:
        st.warning("Please sign in to view your history.")

# Footer
st.markdown("---")
st.markdown("<div style='text-align: center; color: #6c757d;'>Developed by xAI. Powered by AI.</div>", unsafe_allow_html=True)