import streamlit as st
import pandas as pd
import numpy as np
from cancellation_system import CancellationVisualizer
import os
import hashlib
import json
import matplotlib.pyplot as plt
import seaborn as sns
import base64

# Constants
USERS_FILE = 'users.json'
os.makedirs('outputs', exist_ok=True)

# Simple users storage (local JSON with hashed passwords) - demo only
def load_users():
    if not os.path.exists(USERS_FILE):
        # Create default users
        users = {
            'admin': hashlib.sha256('admin123'.encode()).hexdigest()
        }
        with open(USERS_FILE, 'w') as f:
            json.dump(users, f)
        return users
    with open(USERS_FILE, 'r') as f:
        return json.load(f)


def save_user(username, password):
    users = load_users()
    users[username] = hashlib.sha256(password.encode()).hexdigest()
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f)


# Initialize session state variables
for key, val in {
    'logged_in': False,
    'username': '',
    'view': 'login',
    'file_description': ''
}.items():
    if key not in st.session_state:
        st.session_state[key] = val


def login_page():
    st.title("AeroInsight")
    # Attempt to set a full-page background image for the login screen.
    # We'll read the image file, base64-encode it and inject CSS that sets
    # the Streamlit app background to the image. We also style the content
    # container to be slightly translucent for readability.
    img_path = r"c:\\Users\\Hp\\Downloads\\Download free image of Airplane aircraft vehicle landing_ by Kappy about cloud, sunset, airplane, sky, and city 13807046.jpeg"
    try:
        if os.path.exists(img_path):
            with open(img_path, "rb") as f:
                data = f.read()
            b64 = base64.b64encode(data).decode()
            css = f"""
            <style>
            .stApp {{
              background-image: url("data:image/jpeg;base64,{b64}");
              background-size: cover;
              background-position: center;
              background-repeat: no-repeat;
            }}
            /* Make the main block container slightly translucent and centered */
            .stApp .block-container{{
              background-color: rgba(255,255,255,0.85);
              max-width: 760px;
              margin: 4rem auto;
              padding: 2rem 2rem;
              border-radius: 10px;
            }}
            </style>
            """
            st.markdown(css, unsafe_allow_html=True)
    except Exception:
        # If anything goes wrong (path encoding, permissions), continue silently
        pass
    st.subheader("Login")

    username = st.text_input("Username", key='login_username')
    password = st.text_input("Password", type="password", key='login_password')

    if st.button("Login"):
        users = load_users()
        hashed = hashlib.sha256(password.encode()).hexdigest()
        if username in users and users[username] == hashed:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.view = 'main'
            st.success(f"Welcome {username} 🎉")
            st.rerun()
        else:
            st.error("Invalid username or password")

    st.write("---")
    st.write("Don't have an account? Register below.")
    if st.button("Register an account"):
        st.session_state.view = 'register'
        st.rerun()


def register_page():
    st.title("Register")
    st.info("Create a new account for the demo dashboard.")

    username = st.text_input("Choose a username", key='reg_username')
    password = st.text_input("Choose a password", type="password", key='reg_password')
    password2 = st.text_input("Confirm password", type="password", key='reg_password2')

    if st.button("Create account"):
        if not username or not password:
            st.error("Please provide username and password")
        elif password != password2:
            st.error("Passwords do not match")
        else:
            users = load_users()
            if username in users:
                st.error("Username already exists")
            else:
                save_user(username, password)
                st.success("Account created — you can now log in")
                st.session_state.view = 'login'
                st.rerun()

    if st.button("Back to Login"):
        st.session_state.view = 'login'
        st.rerun()


def generate_generic_plots(df, selections):
    figs = []
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

    # Line plot: first numeric column over index or a time column if present
    if 'Line Plots/Graphs' in selections and numeric_cols:
        fig, ax = plt.subplots()
        df[numeric_cols[0]].plot.line(ax=ax)
        ax.set_title(f'Line plot: {numeric_cols[0]}')
        figs.append((fig, 'line'))

    # Bar plot: top counts of first categorical column
    if 'Bar Charts/Plots' in selections and cat_cols:
        fig, ax = plt.subplots()
        df[cat_cols[0]].value_counts().head(10).plot.bar(ax=ax)
        ax.set_title(f'Bar chart: {cat_cols[0]}')
        figs.append((fig, 'bar'))

    # Histograms
    if 'Histograms' in selections and numeric_cols:
        fig, ax = plt.subplots()
        df[numeric_cols[0]].plot.hist(ax=ax, bins=30)
        ax.set_title(f'Histogram: {numeric_cols[0]}')
        figs.append((fig, 'hist'))

    # Box plots
    if 'Box Plots' in selections and numeric_cols:
        fig, ax = plt.subplots()
        df[numeric_cols].plot.box(ax=ax)
        ax.set_title('Box plots (numeric columns)')
        figs.append((fig, 'box'))

    # Area plots
    if 'Area Plots' in selections and numeric_cols:
        fig, ax = plt.subplots()
        df[numeric_cols[:3]].plot.area(ax=ax, alpha=0.5)
        ax.set_title('Area plot (first 3 numeric cols)')
        figs.append((fig, 'area'))

    # Pie chart (first categorical top values)
    if 'Pie Charts' in selections and cat_cols:
        fig, ax = plt.subplots()
        df[cat_cols[0]].value_counts().head(6).plot.pie(ax=ax, autopct='%1.1f%%')
        ax.set_ylabel('')
        ax.set_title(f'Pie chart: {cat_cols[0]}')
        figs.append((fig, 'pie'))

    # Heatmap (correlation)
    if 'Heatmaps' in selections and len(numeric_cols) >= 2:
        fig, ax = plt.subplots(figsize=(6, 5))
        sns.heatmap(df[numeric_cols].corr(), annot=True, fmt='.2f', ax=ax)
        ax.set_title('Correlation heatmap')
        figs.append((fig, 'heatmap'))

    # Hexbin (first two numeric)
    if 'Hexagonal Bin Plots' in selections and len(numeric_cols) >= 2:
        fig, ax = plt.subplots()
        ax.hexbin(df[numeric_cols[0]], df[numeric_cols[1]], gridsize=25, cmap='Blues')
        ax.set_xlabel(numeric_cols[0])
        ax.set_ylabel(numeric_cols[1])
        ax.set_title('Hexbin plot')
        figs.append((fig, 'hexbin'))

    return figs


def main_app():
    st.title(f"Welcome {st.session_state.username} ✨")

    # Logout
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.view = 'login'
        st.rerun()

    st.sidebar.header("Upload Your Data")
    uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type=["csv"])
    st.sidebar.markdown("\nProvide a short sentence describing the uploaded file:")
    desc = st.sidebar.text_input("File description", value=st.session_state.get('file_description', ''))
    if desc:
        st.session_state.file_description = desc

    df = None
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.success("File loaded")
            if st.session_state.file_description:
                st.markdown(f"**Description:** {st.session_state.file_description}")
        except Exception as e:
            st.error(f"Error loading file: {e}")

    # Option to use demo data
    if df is None:
        if st.button("Use demo data"):
            data = {
                'origin': ['JFK', 'LAX', 'ORD', 'DFW'] * 25,
                'dest': ['LAX', 'ORD', 'DFW', 'JFK'] * 25,
                'cancelled': np.random.binomial(1, 0.15, 100),
                'weather_delay': np.random.exponential(20, 100),
                'month': np.random.randint(1, 13, 100)
            }
            df = pd.DataFrame(data)
            st.success('Demo data loaded')

    st.markdown("---")
    st.header("Visualization options")
    plot_types = [
        'Line Plots/Graphs', 'Bar Charts/Plots', 'Histograms', 'Box Plots',
        'Area Plots', 'Pie Charts', 'Heatmaps', 'Hexagonal Bin Plots'
    ]
    selections = st.multiselect("Select plot types to generate", plot_types)

    if selections and df is None:
        st.warning('Please upload a CSV or load demo data first.')

    if st.button('Generate selected visualizations'):
        if df is None:
            st.error('No data available')
        else:
            with st.spinner('Generating plots...'):
                figs = generate_generic_plots(df, selections)
                for fig, kind in figs:
                    st.pyplot(fig)

    st.markdown("---")
    st.header("Advanced visualizations")
    st.write('Route network, seasonal patterns and weather impact (specialized charts)')
    if st.button('Generate advanced visualizations'):
        with st.spinner('Generating advanced visualizations...'):
            empty_df = pd.DataFrame(
                {
                    'origin': [], 'dest': [], 'cancelled': [], 'weather_delay': [], 'month': []
                },
                dtype={
                    'origin': str, 'dest': str, 'cancelled': int,
                    'weather_delay': float, 'month': int
                }
            )
            viz = CancellationVisualizer(df if df is not None else empty_df)
            viz.generate_all_visualizations()
            st.image('outputs/route_network.png')
            st.image('outputs/seasonal_patterns.png')
            st.image('outputs/weather_impact.png')


def main():
    # route views
    if st.session_state.view == 'login':
        login_page()
    elif st.session_state.view == 'register':
        register_page()
    else:
        if not st.session_state.logged_in:
            st.session_state.view = 'login'
            login_page()
        else:
            main_app()


if __name__ == "__main__":
    main()
