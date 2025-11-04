import streamlit as st
import pandas as pd
import numpy as np
from cancellation_system import CancellationVisualizer
import os
import hashlib
import matplotlib.pyplot as plt
import seaborn as sns
import base64

# Page configuration
st.set_page_config(page_title="AeroInsight", page_icon="✈️", layout="wide")

# Add CSS to make all headings and labels white
st.markdown("""
    <style>
    h1, h2, h3, h4, h5, h6 {
        color: white !important;
    }
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        color: white !important;
    }
    .stMarkdown p {
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ''
if 'df' not in st.session_state:
    st.session_state.df = None

# Demo credentials
DEMO_USERS = {
    'admin': hashlib.sha256('admin123'.encode()).hexdigest()
}


def check_password(username, password):
    if username not in DEMO_USERS:
        return False
    return DEMO_USERS[username] == hashlib.sha256(password.encode()).hexdigest()


def login_page():
    # Set background image for the login screen
    img_path = r"c:\Users\Hp\Downloads\Download free image of Airplane aircraft vehicle landing_ by Kappy about cloud, sunset, airplane, sky, and city 13807046.jpeg"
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
              background-attachment: fixed;
            }}
            /* Make the main block container slightly translucent and centered */
            .stApp .block-container{{
              background-color: rgba(255,255,255,0.85);
              max-width: 760px;
              margin: 4rem auto;
              padding: 2rem 2rem;
              border-radius: 10px;
              box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }}
            /* Override global white styles for login page - force black */
            .stApp .block-container h1,
            .stApp .block-container h3,
            .stApp .block-container p {{
              color: black !important;
            }}
            .stMarkdown h1[style*="color: black"],
            .stMarkdown h3[style*="color: black"],
            .stMarkdown p[style*="color: black"] {{
              color: black !important;
            }}
            </style>
            """
            st.markdown(css, unsafe_allow_html=True)
    except Exception as e:
        # If anything goes wrong (path encoding, permissions), continue silently
        pass
    
    # Always add CSS override to force black text on login page
    st.markdown("""
    <style>
    /* Force black text on login page elements */
    .stApp .block-container h1,
    .stApp .block-container h3,
    .stApp .block-container p {
        color: black !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown("<h1 style='color: black; text-align: center;'>AeroInsight</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='color: black; text-align: center;'>Login</h3>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<p style='color: black;'>Username</p>", unsafe_allow_html=True)
        username = st.text_input("", key="username_input")
        st.markdown("<p style='color: black;'>Password</p>", unsafe_allow_html=True)
        password = st.text_input("", type="password", key="password_input")

        if st.button("Login", use_container_width=True):
            if check_password(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("Logged in successfully!")
                st.rerun()
            else:
                st.error("Invalid username or password")

        st.markdown("<p style='color: black; text-align: center;'>Demo Credentials</p>", unsafe_allow_html=True)
        st.code("Username: admin\nPassword: admin123")


def create_demo_data():
    return pd.DataFrame({
        'origin': ['JFK', 'LAX', 'ORD', 'DFW'] * 25,
        'dest': ['LAX', 'ORD', 'DFW', 'JFK'] * 25,
        'date': pd.date_range(start='2023-01-01', periods=100),
        'weather': ['Clear', 'Rain', 'Snow', 'Storm'] * 25,
        'cancelled': np.random.binomial(1, 0.15, 100),
        'weather_delay': np.random.exponential(20, 100),
        'month': np.random.randint(1, 13, 100)
    })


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
    st.markdown("<h1 style='color: white; text-align: center;'>Flight Analysis Dashboard</h1>", unsafe_allow_html=True)

    # Logout button in sidebar
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ''
        st.session_state.df = None
        st.rerun()

    # File upload section in sidebar
    st.sidebar.header("Upload Your Data")
    uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type=["csv"])
    
    df = None
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.session_state.df = df
            st.sidebar.success("File loaded successfully!")
        except Exception as e:
            st.sidebar.error(f"Error loading file: {e}")
    elif st.session_state.df is not None:
        df = st.session_state.df

    # Option to use demo data
    if df is None:
        if st.sidebar.button("Use demo data"):
            df = create_demo_data()
            st.session_state.df = df
            st.sidebar.success('Demo data loaded')

    # Create outputs directory if it doesn't exist
    os.makedirs('outputs', exist_ok=True)

    # Visualization options section
    st.markdown("---")
    st.markdown("<h2 style='color: white;'>Visualization Options</h2>", unsafe_allow_html=True)
    
    plot_types = [
        'Line Plots/Graphs', 'Bar Charts/Plots', 'Histograms', 'Box Plots',
        'Area Plots', 'Pie Charts', 'Heatmaps', 'Hexagonal Bin Plots'
    ]
    selections = st.multiselect("Select plot types to generate", plot_types)

    if selections and df is None:
        st.warning('Please upload a CSV file or load demo data first.')

    if st.button('Generate Selected Visualizations'):
        if df is None:
            st.error('No data available. Please upload a CSV file or load demo data.')
        else:
            with st.spinner('Generating plots...'):
                figs = generate_generic_plots(df, selections)
                if figs:
                    for fig, kind in figs:
                        st.pyplot(fig)
                        plt.close(fig)
                else:
                    st.warning('No plots generated. Please select plot types and ensure your data has the required columns.')

    # Advanced visualizations section
    st.markdown("---")
    st.markdown("<h2 style='color: white;'>Advanced Visualizations</h2>", unsafe_allow_html=True)
    st.write('Route network, seasonal patterns and weather impact (specialized charts)')
    
    if st.button('Generate Advanced Visualizations'):
        if df is None:
            st.error('No data available. Please upload a CSV file or load demo data.')
        else:
            with st.spinner('Generating advanced visualizations...'):
                try:
                    visualizer = CancellationVisualizer(df)
                    visualizer.generate_all_visualizations()
                    
                    # Display visualizations in a grid layout
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if os.path.exists('outputs/route_network.png'):
                            st.image('outputs/route_network.png', caption='Route Network Analysis', use_column_width=True)
                        if os.path.exists('outputs/seasonal_patterns.png'):
                            st.image('outputs/seasonal_patterns.png', caption='Seasonal Patterns Analysis', use_column_width=True)
                    
                    with col2:
                        if os.path.exists('outputs/weather_impact.png'):
                            st.image('outputs/weather_impact.png', caption='Weather Impact Analysis', use_column_width=True)
                except Exception as e:
                    st.error(f'Error generating advanced visualizations: {e}')


def main():
    if not st.session_state.logged_in:
        login_page()
    else:
        main_app()


if __name__ == "__main__":
    main()
