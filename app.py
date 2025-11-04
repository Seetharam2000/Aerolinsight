import streamlit as st
import pandas as pd
import numpy as np
from cancellation_system import CancellationVisualizer
import os
import hashlib

# Page configuration
st.set_page_config(page_title="AeroInsight", page_icon="✈️", layout="wide")

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'show_register' not in st.session_state:
    st.session_state.show_register = False
if 'users' not in st.session_state:
    st.session_state.users = {
        'admin': hashlib.sha256('admin123'.encode()).hexdigest()
    }

def check_password(username, password):
    if username not in st.session_state.users:
        return False
    return st.session_state.users[username] == hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    if username in st.session_state.users:
        return False, "Username already exists"
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    st.session_state.users[username] = hashlib.sha256(password.encode()).hexdigest()
    return True, "Registration successful"


def register_page():
    # Set background image
    st.markdown(
        """
        <style>
        .stApp {
            background-image: url("https://images.unsplash.com/photo-1569154941061-e231b4725ef1");
            background-size: cover;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    st.markdown("<h1 style='color: white; text-align: center;'>AeroInsight</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='color: white; text-align: center;'>Register</h3>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<p style='color: white;'>Username</p>", unsafe_allow_html=True)
        username = st.text_input("", key="reg_username_input")
        st.markdown("<p style='color: white;'>Password</p>", unsafe_allow_html=True)
        password = st.text_input("", type="password", key="reg_password_input")
        st.markdown("<p style='color: white;'>Confirm Password</p>", unsafe_allow_html=True)
        confirm_password = st.text_input("", type="password", key="reg_confirm_password")

        if st.button("Register", use_container_width=True):
            if password != confirm_password:
                st.error("Passwords do not match")
            else:
                success, message = register_user(username, password)
                if success:
                    st.success(message)
                    st.session_state.show_register = False
                    st.rerun()
                else:
                    st.error(message)

        if st.button("Back to Login", use_container_width=True):
            st.session_state.show_register = False
            st.rerun()

def login_page():
    # Set background image
    st.markdown(
        """
        <style>
        .stApp {
            background-image: url("https://images.unsplash.com/photo-1569154941061-e231b4725ef1");
            background-size: cover;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    st.markdown("<h1 style='color: white; text-align: center;'>AeroInsight</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='color: white; text-align: center;'>Login</h3>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<p style='color: white;'>Username</p>", unsafe_allow_html=True)
        username = st.text_input("", key="username_input")
        st.markdown("<p style='color: white;'>Password</p>", unsafe_allow_html=True)
        password = st.text_input("", type="password", key="password_input")

        if st.button("Login", use_container_width=True):
            if check_password(username, password):
                st.session_state.logged_in = True
                st.success("Logged in successfully!")
                st.rerun()
            else:
                st.error("Invalid username or password")

        if st.button("Register New Account", use_container_width=True):
            st.session_state.show_register = True
            st.rerun()

        st.markdown("<p style='color: white; text-align: center;'>Demo Credentials</p>", unsafe_allow_html=True)
        st.code("Username: admin\nPassword: admin123")


def create_demo_data():
    return pd.DataFrame({
        'origin': ['JFK', 'LAX', 'ORD', 'DFW'] * 25,
        'dest': ['LAX', 'ORD', 'DFW', 'JFK'] * 25,
        'date': pd.date_range(start='2023-01-01', periods=100),
        'weather': ['Clear', 'Rain', 'Snow', 'Storm'] * 25
    })


def main_app():
    st.markdown("<h1 style='color: white; text-align: center;'>Flight Analysis Dashboard</h1>", unsafe_allow_html=True)

    # Logout button in sidebar
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # File upload option in sidebar
    st.sidebar.markdown("<h3 style='color: white;'>Upload Flight Data</h3>", unsafe_allow_html=True)
    uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type="csv")
    
    # Create outputs directory if it doesn't exist
    os.makedirs('outputs', exist_ok=True)

    # Generate visualizations if they don't exist
    if not os.path.exists('outputs/route_network.png'):
        with st.spinner("Generating visualizations..."):
            df = create_demo_data()
            visualizer = CancellationVisualizer(df)
            visualizer.generate_all_visualizations()

    # Display visualizations in a grid layout
    st.markdown("<h2 style='color: white; text-align: center;'>Flight Cancellation Analysis</h2>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        if os.path.exists('outputs/route_network.png'):
            st.image('outputs/route_network.png', caption='Route Network Analysis', use_column_width=True)
        if os.path.exists('outputs/seasonal_patterns.png'):
            st.image('outputs/seasonal_patterns.png', caption='Seasonal Patterns Analysis', use_column_width=True)

    with col2:
        if os.path.exists('outputs/weather_impact.png'):
            st.image('outputs/weather_impact.png', caption='Weather Impact Analysis', use_column_width=True)


def main():
    if not st.session_state.logged_in:
        if st.session_state.show_register:
            register_page()
        else:
            login_page()
    else:
        main_app()


if __name__ == "__main__":
    main()
