import streamlit as st
from datetime import datetime
from database import register_user, user_exists, save_user_history, get_user_history

def show_user_management():
    """Handle user registration and history display."""
    st.sidebar.header("User Management")
    
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    
    if st.session_state.user_id:
        st.sidebar.write(f"Logged in as: {st.session_state.user_id}")
        if st.sidebar.button("Logout"):
            st.session_state.user_id = None
            st.success("Logged out successfully!")
        
        # Show user history
        st.sidebar.subheader("Your History")
        history = get_user_history(st.session_state.user_id)
        if history:
            for entry in history:
                st.sidebar.write(f"**Date**: {entry[3]}")
                st.sidebar.write(f"**Symptoms**: {entry[1]}")
                st.sidebar.write(f"**Predicted Diseases**: {entry[2]}")
                st.sidebar.markdown("---")
        else:
            st.sidebar.write("No history found.")
    else:
        st.sidebar.subheader("Register or Login")
        user_id = st.sidebar.text_input("Choose a unique User ID")
        dob = st.sidebar.date_input("Date of Birth", min_value=datetime(1900, 1, 1), max_value=datetime.today())
        email = st.sidebar.text_input("Email (optional)")
        
        if st.sidebar.button("Register"):
            if not user_id:
                st.sidebar.error("User ID is required.")
            elif user_exists(user_id):
                st.sidebar.error("User ID already taken. Please choose another.")
            else:
                if register_user(user_id, dob, email or None):
                    st.session_state.user_id = user_id
                    st.sidebar.success("Registered successfully!")
                else:
                    st.sidebar.error("Registration failed. Please try again.")
        
        if st.sidebar.button("Login"):
            if user_exists(user_id):
                st.session_state.user_id = user_id
                st.sidebar.success("Logged in successfully!")
            else:
                st.sidebar.error("User ID not found. Please register or try another ID.")

def save_history_if_logged_in(symptoms: str, predicted_diseases: str):
    """Save history if user is logged in."""
    if st.session_state.get("user_id"):
        save_user_history(st.session_state.user_id, symptoms, predicted_diseases)