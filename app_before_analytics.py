# app.py — This is the main entry point for MoodFlix AI
# Save this file inside your moodflix/ folder

import streamlit as st

# --- Page configuration (must be the FIRST streamlit command) ---
st.set_page_config(
    page_title="MoodFlix AI",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Your TMDB API Key --- 
# Paste your API key here (the long one from TMDB settings)
TMDB_API_KEY = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiIwMTQyODMzMmE1N2RiMzE1MzhhM2Q1ZDk1NzY0MjM3ZSIsIm5iZiI6MTc3OTk2NjEzMS45NjQsInN1YiI6IjZhMTgyMGIzMmRhMmI0NGY2YzE1NmZjNSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.Khmmd0xchAHCR_i68ygubhvWKKT4W-MSoThJLPUVwgo"
# --- Share API key with all pages via session_state ---
import streamlit as st  # already imported, skip if duplicate
if "tmdb_api_key" not in st.session_state:
    st.session_state["tmdb_api_key"] = TMDB_API_KEY

# --- Custom CSS to make it look like Netflix ---
st.markdown("""
<style>
    /* Dark background like Netflix */
    .stApp {
        background-color: #141414;
        color: white;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #000000;
    }
    
    /* Red accent color for buttons */
    .stButton > button {
        background-color: #E50914;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 10px 20px;
        font-weight: bold;
        font-size: 16px;
    }
    
    .stButton > button:hover {
        background-color: #b20710;
        color: white;
    }
    
    /* Make text white */
    h1, h2, h3, p {
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# --- Hero Section ---
st.markdown("""
<div style="text-align: center; padding: 40px 0;">
    <h1 style="font-size: 60px; color: #E50914; font-weight: 900; margin-bottom: 0;">
        🎬 MoodFlix AI
    </h1>
    <p style="font-size: 22px; color: #aaaaaa; margin-top: 10px;">
        Your AI-powered entertainment companion
    </p>
</div>
""", unsafe_allow_html=True)

# --- Feature Cards ---
st.markdown("---")
st.markdown("<h2 style='text-align:center;'>What can MoodFlix do?</h2>", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div style="background:#1f1f1f; padding:20px; border-radius:10px; text-align:center; border: 1px solid #333;">
        <div style="font-size:40px;">🎯</div>
        <h3 style="color:#E50914;">Smart Recommendations</h3>
        <p style="color:#aaa; font-size:13px;">Get movie suggestions based on your taste and preferences</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style="background:#1f1f1f; padding:20px; border-radius:10px; text-align:center; border: 1px solid #333;">
        <div style="font-size:40px;">😊</div>
        <h3 style="color:#E50914;">Mood Detection</h3>
        <p style="color:#aaa; font-size:13px;">Webcam reads your mood and suggests the perfect movie</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div style="background:#1f1f1f; padding:20px; border-radius:10px; text-align:center; border: 1px solid #333;">
        <div style="font-size:40px;">📊</div>
        <h3 style="color:#E50914;">Watch Analytics</h3>
        <p style="color:#aaa; font-size:13px;">Beautiful charts of your viewing habits and preferences</p>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div style="background:#1f1f1f; padding:20px; border-radius:10px; text-align:center; border: 1px solid #333;">
        <div style="font-size:40px;">🚫</div>
        <h3 style="color:#E50914;">Spoiler Blocker</h3>
        <p style="color:#aaa; font-size:13px;">Never get spoiled again — AI detects and hides spoilers</p>
    </div>
    """, unsafe_allow_html=True)

# --- Stats Bar ---
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="🎬 Movies in Database", value="1,000,000+")
with col2:
    st.metric(label="😊 Moods Detected", value="7 Emotions")
with col3:
    st.metric(label="⚡ Powered by", value="TMDB API + AI")

# --- Navigation hint ---
st.markdown("---")
st.info("👈 Use the sidebar to navigate between features!")

# --- Footer ---
st.markdown("""
<div style="text-align:center; padding: 20px; color: #555; font-size:12px;">
    MoodFlix AI — A college project | Built with Streamlit & Python
</div>
""", unsafe_allow_html=True)