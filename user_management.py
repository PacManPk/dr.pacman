import streamlit as st
from datetime import datetime
from database import register_user, user_exists, check_user_credentials, save_user_history

def show_user_management():
    """Handle user registration and login with a single form toggle."""
    st.sidebar.header("User Management 🧑‍⚕️")
    
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    
    if st.session_state.user_id:
        st.sidebar.write(f"Welcome, {st.session_state.user_id}!")
        if st.sidebar.button("Logout", key="logout_button"):
            st.session_state.user_id = None
            st.success("Logged out successfully!")
    else:
        # Toggle between sign-in and register
        form_type = st.sidebar.selectbox("Choose Action", ["Sign In", "Register"], key="form_type")
        
        if form_type == "Sign In":
            with st.sidebar.form("login_form"):
                st.markdown("### Sign In")
                login_user_id = st.text_input("User ID", key="login_user_id")
                login_password = st.text_input("Password", type="password", key="login_password")
                submit_login = st.form_submit_button("Sign In")
            
            if submit_login:
                if not login_user_id or not login_password:
                    st.sidebar.error("Please enter both User ID and Password.")
                elif check_user_credentials(login_user_id, login_password):
                    st.session_state.user_id = login_user_id
                    st.sidebar.success("Signed in successfully!")
                else:
                    st.sidebar.error("Invalid User ID or Password.")
        
        else:  # Register
            with st.sidebar.form("register_form"):
                st.markdown("### Register")
                reg_user_id = st.text_input("Choose a unique User ID", key="reg_user_id")
                full_name = st.text_input("Full Name", key="reg_full_name")
                dob = st.date_input("Date of Birth", min_value=datetime(1900, 1, 1), max_value=datetime.today(), key="reg_dob")
                email = st.text_input("Email (optional)", key="reg_email")
                reg_password = st.text_input("Password", type="password", key="reg_password")
                submit_register = st.form_submit_button("Register")
            
            if submit_register:
                if not reg_user_id or not reg_password or not full_name:
                    st.sidebar.error("User ID, Full Name, and Password are required.")
                elif user_exists(reg_user_id):
                    st.sidebar.error("User ID already taken. Please choose another.")
                else:
                    if register_user(reg_user_id, full_name, dob, email or None, reg_password):
                        st.session_state.user_id = reg_user_id
                        st.sidebar.success("Registered successfully!")
                    else:
                        st.sidebar.error("Registration failed. Please try again.")

def save_history_if_logged_in(symptoms: str, predicted_diseases: str):
    """Save history if user is logged in."""
    if st.session_state.get("user_id"):
        save_user_history(st.session_state.user_id, symptoms, predicted_diseases)