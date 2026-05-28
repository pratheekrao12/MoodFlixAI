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
        background-color: #0f0f0f;
        color: white;
        font-family: Inter, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial;
    }

    /* Hide the default Streamlit sidebar completely */
    [data-testid="stSidebar"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }

    /* Global button styling (consistent across pages) */
    .stButton > button {
        background-color: #E50914;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 18px;
        font-weight: 800;
        font-size: 15px;
        box-shadow: 0 4px 12px rgba(233,9,20,0.12);
        transition: transform 0.12s ease, box-shadow 0.12s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 22px rgba(233,9,20,0.18);
        background-color: #c4060f;
    }

    /* Headings and body text */
    h1, h2, h3, p { color: white !important; }

    /* Feature cards styling */
    .feature-card {
        background: linear-gradient(180deg, #1b1b1b 0%, #171717 100%);
        border-radius: 12px;
        padding: 22px;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.04);
        transition: transform 0.22s ease, box-shadow 0.22s ease, filter 0.22s ease;
        cursor: pointer;
    }
    .feature-card:hover {
        transform: translateY(-6px) scale(1.01);
        box-shadow: 0 20px 50px rgba(0,0,0,0.6), 0 0 18px rgba(233,9,20,0.08) inset;
        filter: saturate(1.05);
    }
    .feature-emoji { font-size: 42px; margin-bottom: 8px; }
    .feature-title { color: #E50914; font-weight:900; margin:6px 0 4px 0; }
    .feature-desc { color: #bfbfbf; font-size:13px; }

    /* Hero tweaks */
    .hero-title { font-size: 72px; font-weight: 900; letter-spacing: -1px; margin: 6px 0; }
    .hero-sub { color: #bdbdbd; font-size:20px; margin-top:8px; }

    /* Footer */
    .mf-footer { text-align:center; padding:18px 0; color:#6b6b6b; font-size:12px; }

    /* Cards and metrics spacing */
    .section-header { margin-top: 28px; margin-bottom: 12px; }

</style>
""", unsafe_allow_html=True)

# --- Hero Section ---
st.markdown("""
<div style="display:flex; align-items:center; justify-content:center; padding: 48px 0 8px 0;">
    <div style="max-width:1100px; text-align:center;">
        <div class="hero-title">🎬 MoodFlix AI</div>
        <div class="hero-sub">A polished movie discovery experience — recommendations, mood detection, analytics.</div>
    </div>
</div>
""", unsafe_allow_html=True)

# --- Feature Cards ---
st.markdown("---")
st.markdown("<h2 style='text-align:center; margin-top:18px;'>What can MoodFlix do?</h2>", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("🎯 Smart Recommendations", key="nav_recommendations", use_container_width=True):
        st.switch_page("pages/01_recommendations.py")
    st.markdown("""
    <div class="feature-card">
        <div class="feature-emoji">🎯</div>
        <div class="feature-title">Smart Recommendations</div>
        <div class="feature-desc">Get movie suggestions based on your taste and preferences</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    if st.button("😊 Mood Detection", key="nav_mood", use_container_width=True):
        st.switch_page("pages/02_mood_detection.py")
    st.markdown("""
    <div class="feature-card">
        <div class="feature-emoji">😊</div>
        <div class="feature-title">Mood Detection</div>
        <div class="feature-desc">Webcam reads your mood and suggests the perfect movie</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    if st.button("📊 Watch Analytics", key="nav_analytics", use_container_width=True):
        st.switch_page("pages/03_analytics_dashboard.py")
    st.markdown("""
    <div class="feature-card">
        <div class="feature-emoji">📊</div>
        <div class="feature-title">Watch Analytics</div>
        <div class="feature-desc">Beautiful charts of your viewing habits and preferences</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    if st.button("🚫 Spoiler Blocker", key="nav_spoiler", use_container_width=True):
        st.switch_page("pages/04_spoiler_blocker.py")
    st.markdown("""
    <div class="feature-card">
        <div class="feature-emoji">🚫</div>
        <div class="feature-title">Spoiler Blocker</div>
        <div class="feature-desc">Never get spoiled again — AI detects and hides spoilers</div>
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
st.info("🎟️ Click a feature card above to explore MoodFlix without the sidebar.")

# --- Footer ---
st.markdown("""
<div class="mf-footer">
    <div>MoodFlix AI — A polished student project</div>
    <div style="margin-top:6px;">Powered by TMDB • DeepFace • Streamlit • Plotly</div>
</div>
""", unsafe_allow_html=True)