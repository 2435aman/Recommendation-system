import json
import os
import streamlit as st

class login_page():

    def load_user():
        if os.path.exists('users.json'):
            with open('users.json', 'r') as f:
                return json.load(f)
        return {}
    
    def save_user(username, password):
        users = login_page.load_user()
        users[username] = password
        with open('users.json', 'w') as f:
            json.dump(users, f)

    def page():
        st.markdown(
            '<h1 style="text-align: center; color: #E50914;">BOLLYWOOD AI</h1>',
            unsafe_allow_html=True
        )

        _, col2, _ = st.columns([1, 2, 1])
        with col2:
            tab1, tab2 = st.tabs(["Login", "Sign Up"])

        with tab1:
            st.subheader("Sign In")
            login_user = st.text_input("Username", key="l_user")
            login_pass = st.text_input("Password", type="password", key="l_pass")

            if st.button("Sign In"):
                users = login_page.load_user()
                if login_user in users and users[login_user] == login_pass:
                    st.session_state['logged_in'] = True
                    st.success(f"Welcome back, {login_user}!")
                    st.rerun()
                else:
                    st.error("Invalid Username or Password")

        with tab2:
            st.subheader("Create Account")
            new_user = st.text_input("Choose Username", key="s_user")
            new_pass = st.text_input("Choose Password", type="password", key="s_pass")

            if st.button("Register"):
                users = login_page.load_user()
                if new_user in users:
                    st.error("Username already exists 😕")
                elif new_user and new_pass:
                    login_page.save_user(new_user, new_pass)
                    st.success("Account created! Please Login ✨")
                else:
                    st.warning("Please fill all fields.")

# Initialize session state only once
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# Show login/signup page if not logged in
if not st.session_state['logged_in']:
    login_page.page()

# If logged in show main page
else:
    st.sidebar.markdown(f"**Logged in as:** 🎉")
    if st.sidebar.button("Logout"):
        st.session_state['logged_in'] = False
        st.rerun()

    st.title("Welcome to Bollywood Engine 🍿")