# pages/01_recommendations.py
# Movie Recommendations page — Netflix-style UI
# Uses functions from utils/tmdb_api.py

import streamlit as st
import sys
import os

# --- Tell Python where to find our utils folder ---
# This line is needed because pages/ is a sub-folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.tmdb_api import (
    fetch_trending_movies,
    search_movies,
    fetch_movies_by_genre,
    get_poster_url,
    get_year,
    get_rating_color,
    GENRE_MAP
)

# ─── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="MoodFlix — Recommendations",
    page_icon="🎬",
    layout="wide"
)

# ─── Read API key from app.py's session, or let user paste it ───
# We store the key in Streamlit's session_state so all pages share it
if "tmdb_api_key" not in st.session_state:
    st.session_state.tmdb_api_key = ""

# ─── Full-page dark theme CSS ────────────────────────────────────
st.markdown("""
<style>
    /* Hide default sidebar */
    [data-testid="stSidebar"] { display: none; }
    [data-testid="collapsedControl"] { display: none; }
    
    .stApp { background-color: #141414; }

    /* Movie card container */
    .movie-card {
        background: #1f1f1f;
        border-radius: 8px;
        overflow: hidden;
        transition: transform 0.2s;
        border: 1px solid #2a2a2a;
        margin-bottom: 16px;
    }
    .movie-card:hover { transform: scale(1.03); }

    /* Title text inside cards */
    .movie-title {
        font-size: 14px;
        font-weight: 700;
        color: #ffffff;
        margin: 8px 8px 2px 8px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* Meta line: year · rating */
    .movie-meta {
        font-size: 12px;
        color: #aaaaaa;
        margin: 0 8px 8px 8px;
    }

    /* Rating badge */
    .rating-badge {
        display: inline-block;
        padding: 2px 7px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: bold;
        margin-left: 4px;
    }

    /* Section headers */
    .section-header {
        font-size: 24px;
        font-weight: 800;
        color: #ffffff;
        margin: 24px 0 12px 0;
        border-left: 4px solid #E50914;
        padding-left: 12px;
    }

    /* Search bar */
    .stTextInput > div > input {
        background-color: #2a2a2a !important;
        color: white !important;
        border: 1px solid #444 !important;
        border-radius: 6px !important;
    }

    /* Selectbox */
    .stSelectbox > div > div {
        background-color: #2a2a2a !important;
        color: white !important;
    }

    /* All regular text white */
    p, label, .stMarkdown { color: #cccccc !important; }
    h1, h2, h3 { color: white !important; }
</style>
""", unsafe_allow_html=True)

# ─── Back to Home Navigation ────────────────────────────────────
if st.button("🏠 Back to Home", use_container_width=False):
    st.switch_page("app.py")
st.markdown("---")

# ─── Main Content ────────────────────────────────────────────────
def render_movie_cards(movies, num_cols=4):
    """
    Takes a list of movie dicts from TMDB and renders them as cards.
    num_cols controls how many cards per row.
    """
    if not movies:
        st.warning("No movies found.")
        return

    # Split movies into rows of num_cols
    for row_start in range(0, min(len(movies), 16), num_cols):
        row_movies = movies[row_start : row_start + num_cols]
        cols = st.columns(num_cols)

        for col, movie in zip(cols, row_movies):
            with col:
                title       = movie.get("title", "Unknown")
                poster_path = movie.get("poster_path")
                rating      = movie.get("vote_average", 0)
                release     = movie.get("release_date", "")
                overview    = movie.get("overview", "No description available.")
                movie_id    = movie.get("id", "")

                poster_url    = get_poster_url(poster_path)
                year          = get_year(release)
                rating_color  = get_rating_color(rating)
                rating_str    = f"{rating:.1f}" if rating else "N/A"

                # Truncate long overviews for the tooltip
                short_overview = overview[:120] + "..." if len(overview) > 120 else overview

                st.markdown(f"""
                <div class="movie-card">
                    <img src="{poster_url}"
                         style="width:100%; aspect-ratio:2/3; object-fit:cover;"
                         onerror="this.src='https://via.placeholder.com/500x750/1f1f1f/E50914?text=No+Poster'">
                    <div class="movie-title" title="{title}">{title}</div>
                    <div class="movie-meta">
                        {year} &nbsp;
                        <span class="rating-badge"
                              style="background:{rating_color}22; color:{rating_color}; border:1px solid {rating_color}55;">
                            ⭐ {rating_str}
                        </span>
                    </div>
                    <div style="font-size:11px; color:#888; margin:0 8px 10px 8px;
                                overflow:hidden; display:-webkit-box;
                                -webkit-line-clamp:3; -webkit-box-orient:vertical;">
                        {short_overview}
                    </div>
                </div>
                """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  PAGE STARTS HERE
# ════════════════════════════════════════════════════════════════

# ─── Header ─────────────────────────────────────────────────────
st.markdown("""
<div style="padding: 20px 0 10px 0;">
    <h1 style="font-size:42px; font-weight:900; color:#E50914; margin:0;">
        🎬 Movie Recommendations
    </h1>
    <p style="color:#888; margin-top:4px;">
        Trending picks, smart search, and genre filtering — all powered by TMDB
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ─── API Key input (shown only if not already set) ───────────────
# Pull the key from app.py via query params or session_state
# Easiest approach for beginners: enter it once per session

API_KEY = st.session_state.get("tmdb_api_key", "")

if not API_KEY:
    st.markdown("### 🔑 Enter your TMDB API Key to continue")
    key_input = st.text_input(
        "Paste your TMDB Read Access Token here:",
        type="password",
        placeholder="eyJhbGciOiJIUzI1NiJ9..."
    )
    if key_input:
        st.session_state.tmdb_api_key = key_input
        st.success("API key saved! Reloading...")
        st.rerun()
    st.stop()  # don't render anything else until key is set

# ─── Controls row ────────────────────────────────────────────────
ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([3, 2, 1])

with ctrl_col1:
    search_query = st.text_input(
        "🔍 Search for a movie",
        placeholder="e.g. Inception, Avengers, Parasite...",
        label_visibility="collapsed"
    )

with ctrl_col2:
    genre_options = ["🎬 All Genres"] + list(GENRE_MAP.keys())
    selected_genre = st.selectbox(
        "Genre",
        options=genre_options,
        label_visibility="collapsed"
    )

with ctrl_col3:
    search_btn = st.button("Search", use_container_width=True)

st.markdown("---")

# ═══════════════════════════════════════════════════════════════
#  LOGIC: decide what to show based on user input
# ═══════════════════════════════════════════════════════════════

if search_query and (search_btn or search_query):
    # ── Search results ──────────────────────────────────────────
    st.markdown(f'<div class="section-header">🔍 Results for "{search_query}"</div>', unsafe_allow_html=True)

    with st.spinner("Searching TMDB..."):
        results = search_movies(API_KEY, search_query)

    if isinstance(results, dict) and "error" in results:
        st.error(f"Search failed: {results['error']}")
    elif not results:
        st.warning("No movies found for that search. Try a different title.")
    else:
        st.success(f"Found {len(results)} result(s)")
        render_movie_cards(results, num_cols=4)

elif selected_genre != "🎬 All Genres":
    # ── Genre filter results ─────────────────────────────────────
    genre_name = selected_genre
    genre_id   = GENRE_MAP[genre_name]

    st.markdown(f'<div class="section-header">🎭 Top {genre_name} Movies</div>', unsafe_allow_html=True)

    with st.spinner(f"Fetching {genre_name} movies..."):
        genre_movies = fetch_movies_by_genre(API_KEY, genre_id)

    if isinstance(genre_movies, dict) and "error" in genre_movies:
        st.error(genre_movies["error"])
    else:
        render_movie_cards(genre_movies, num_cols=4)

else:
    # ── Default: Trending this week ──────────────────────────────
    st.markdown('<div class="section-header">🔥 Trending This Week</div>', unsafe_allow_html=True)

    with st.spinner("Fetching trending movies from TMDB..."):
        trending = fetch_trending_movies(API_KEY, page=1)

    if isinstance(trending, dict) and "error" in trending:
        st.error(f"Could not load trending movies: {trending['error']}")
        st.info("Check your API key or internet connection.")
    else:
        render_movie_cards(trending, num_cols=4)

    # ── Second row: page 2 of trending ──────────────────────────
    st.markdown('<div class="section-header">💡 More You Might Like</div>', unsafe_allow_html=True)

    with st.spinner("Loading more movies..."):
        trending_p2 = fetch_trending_movies(API_KEY, page=2)

    if isinstance(trending_p2, list):
        render_movie_cards(trending_p2[:8], num_cols=4)

# ─── Footer ──────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#555; font-size:12px; padding:10px 0;">
    Data provided by <span style="color:#E50914;">TMDB</span> — The Movie Database
</div>
""", unsafe_allow_html=True)