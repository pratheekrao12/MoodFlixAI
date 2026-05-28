# pages/02_mood_detection.py
# Mood Detection page — webcam captures your face, AI detects emotion,
# then recommends movies from TMDB based on how you feel.

import streamlit as st
import sys
import os
import time
import cv2

# So Python can find our utils/ folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.mood_engine import (
    capture_single_frame,
    analyze_emotion,
    draw_emotion_overlay,
    frame_to_rgb,
    get_mood_info,
    MOOD_TO_GENRE
)
from utils.tmdb_api import (
    fetch_trending_movies,
    fetch_movies_by_genre,
    get_poster_url,
    get_year,
    get_rating_color
)

# ─── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="MoodFlix — Mood Detector",
    page_icon="😊",
    layout="wide"
)

# ─── Dark Netflix CSS ────────────────────────────────────────────
st.markdown("""
<style>
    /* Hide default sidebar */
    [data-testid="stSidebar"] { display: none; }
    [data-testid="collapsedControl"] { display: none; }
    
    .stApp { background-color: #141414; }
    h1, h2, h3, h4, p { color: white !important; }
    label, .stMarkdown p { color: #cccccc !important; }

    /* Emotion result card */
    .emotion-card {
        background: #1f1f1f;
        border-radius: 12px;
        padding: 24px;
        text-align: center;
        border: 2px solid #E50914;
        margin: 12px 0;
    }

    /* Individual emotion score bar labels */
    .score-row {
        display: flex;
        align-items: center;
        margin: 6px 0;
        gap: 10px;
    }
    .score-label {
        width: 70px;
        font-size: 13px;
        color: #aaa;
        text-align: right;
    }
    .score-bar-bg {
        flex: 1;
        background: #2a2a2a;
        border-radius: 4px;
        height: 10px;
    }
    .score-bar-fill {
        height: 10px;
        border-radius: 4px;
        background: #E50914;
    }
    .score-value {
        width: 45px;
        font-size: 12px;
        color: #888;
    }

    /* Genre recommendation card */
    .genre-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        border: 1px solid #0f3460;
        margin: 12px 0;
    }

    /* Movie cards */
    .movie-card {
        background: #1f1f1f;
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid #2a2a2a;
        margin-bottom: 12px;
    }
    .movie-title {
        font-size: 13px;
        font-weight: 700;
        color: #fff;
        margin: 6px 8px 2px 8px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .movie-meta {
        font-size: 11px;
        color: #aaa;
        margin: 0 8px 8px 8px;
    }

    /* Mood selector buttons */
    .stButton > button {
        background-color: #1f1f1f;
        color: white;
        border: 1px solid #444;
        border-radius: 20px;
        width: 100%;
    }
    .stButton > button:hover {
        background-color: #E50914;
        border-color: #E50914;
    }

    /* The big capture button — override above */
    div[data-testid="stButton"]:first-of-type button {
        background-color: #E50914 !important;
        font-size: 18px !important;
        font-weight: bold !important;
        padding: 14px !important;
        border-radius: 6px !important;
        border: none !important;
    }

    .stProgress > div > div { background-color: #E50914; }
    .stSpinner { color: #E50914 !important; }
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  SESSION STATE SETUP
#  Streamlit re-runs the whole script on every click.
#  session_state lets us remember values between re-runs.
# ════════════════════════════════════════════════════════════════
defaults = {
    "captured_frame":    None,   # the raw OpenCV frame
    "emotion_result":    None,   # dict from analyze_emotion()
    "mood_movies":       None,   # list of TMDB movie dicts
    "current_emotion":   None,   # string like "happy"
    "show_movies":       False,
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ─── Get API key ────────────────────────────────────────────────
API_KEY = st.session_state.get("tmdb_api_key", "")


# ════════════════════════════════════════════════════════════════
#  HELPER FUNCTIONS
# ════════════════════════════════════════════════════════════════

def render_emotion_bars(all_scores):
    """Renders a mini bar chart of all emotion confidence scores."""
    if not all_scores:
        return

    # Sort by score descending
    sorted_scores = sorted(all_scores.items(), key=lambda x: x[1], reverse=True)

    # Normalize scores so they add to 100
    total = sum(v for _, v in sorted_scores)
    if total == 0:
        return

    st.markdown("**Emotion breakdown:**")
    for emotion_name, raw_score in sorted_scores:
        pct = (raw_score / total) * 100 if total > 0 else 0
        info = MOOD_TO_GENRE.get(emotion_name.lower(), {})
        emoji = info.get("emoji", "•")
        bar_color = "#E50914" if pct == max(v for _, v in sorted_scores) else "#444"

        st.markdown(f"""
        <div class="score-row">
            <span class="score-label">{emoji} {emotion_name}</span>
            <div class="score-bar-bg">
                <div class="score-bar-fill"
                     style="width:{min(pct,100):.1f}%; background:{bar_color};"></div>
            </div>
            <span class="score-value">{pct:.1f}%</span>
        </div>
        """, unsafe_allow_html=True)


def render_movie_cards(movies, num_cols=4):
    """Renders movie cards in a grid — reused from recommendations page."""
    if not movies:
        st.info("No movies found for this mood.")
        return

    for row_start in range(0, min(len(movies), 8), num_cols):
        row = movies[row_start: row_start + num_cols]
        cols = st.columns(num_cols)
        for col, movie in zip(cols, row):
            with col:
                title       = movie.get("title", "Unknown")
                poster_path = movie.get("poster_path")
                rating      = movie.get("vote_average", 0)
                release     = movie.get("release_date", "")
                poster_url  = get_poster_url(poster_path)
                year        = get_year(release)
                rc          = get_rating_color(rating)
                rating_str  = f"{rating:.1f}" if rating else "N/A"

                st.markdown(f"""
                <div class="movie-card">
                    <img src="{poster_url}"
                         style="width:100%; aspect-ratio:2/3; object-fit:cover;"
                         onerror="this.src='https://via.placeholder.com/500x750/1f1f1f/E50914?text=No+Poster'">
                    <div class="movie-title" title="{title}">{title}</div>
                    <div class="movie-meta">
                        {year} &nbsp;
                        <span style="background:{rc}22; color:{rc};
                                     border:1px solid {rc}55; border-radius:4px;
                                     padding:1px 6px; font-size:11px; font-weight:bold;">
                            ⭐ {rating_str}
                        </span>
                    </div>
                </div>
                """, unsafe_allow_html=True)


def load_movies_for_mood(emotion, api_key):
    """Fetches movies from TMDB based on detected emotion."""
    mood_info = get_mood_info(emotion)
    genre_id  = mood_info.get("genre_id")

    if genre_id is None:  # neutral → trending
        return fetch_trending_movies(api_key, page=1)
    else:
        return fetch_movies_by_genre(api_key, genre_id)


def _draw_countdown_overlay(frame, text):
    """Draw a small countdown banner on top of the webcam frame."""
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (frame.shape[1], 70), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    cv2.putText(
        frame,
        text,
        (12, 48),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (231, 31, 30),
        3,
        cv2.LINE_AA
    )
    return frame


def capture_countdown(placeholder, duration=5):
    """Open webcam immediately and show a live preview countdown before capture."""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None, "Could not open webcam. Check if it is connected and not used by another app."

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    for _ in range(2):
        cap.read()

    last_frame = None
    for remaining in range(duration, 0, -1):
        ret, frame = cap.read()
        if not ret or frame is None:
            time.sleep(0.2)
            continue

        last_frame = frame
        countdown_text = f"⏳ {remaining}..."
        display_frame = _draw_countdown_overlay(frame.copy(), countdown_text)
        placeholder.image(
            frame_to_rgb(display_frame),
            caption="Position your face clearly before capture",
            width="stretch"
        )
        time.sleep(1)

    ret, frame = cap.read()
    if ret and frame is not None:
        last_frame = frame

    if last_frame is None:
        cap.release()
        placeholder.empty()
        return None, "Webcam opened but could not read a frame. Try again."

    final_display = _draw_countdown_overlay(last_frame.copy(), "📸 Capturing now!")
    placeholder.image(
        frame_to_rgb(final_display),
        caption="Capturing current frame...",
        width="stretch"
    )
    time.sleep(0.8)
    cap.release()
    placeholder.empty()
    return last_frame, None


# ════════════════════════════════════════════════════════════════
#  PAGE HEADER
# ════════════════════════════════════════════════════════════════
if st.button("🏠 Back to Home", use_container_width=False):
    st.switch_page("app.py")
st.markdown("---")

st.markdown("""
<div style="padding:20px 0 10px 0;">
    <h1 style="font-size:42px; font-weight:900; color:#E50914; margin:0;">
        😊 Mood Detector
    </h1>
    <p style="color:#888; margin-top:4px;">
        Let AI read your face and find the perfect movie for how you feel right now
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ════════════════════════════════════════════════════════════════
#  MAIN LAYOUT — two columns: webcam left, results right
# ════════════════════════════════════════════════════════════════
left_col, right_col = st.columns([1, 1], gap="large")

# ─────────────────────────────────────────
#  LEFT COLUMN — webcam + capture button
# ─────────────────────────────────────────
with left_col:
    st.markdown("### 📷 Webcam Capture")
    st.markdown(
        "<p style='color:#888; font-size:13px;'>Click the button below. "
        "Make sure your face is visible and the room is well-lit.</p>",
        unsafe_allow_html=True
    )

    # Show the last captured frame if we have one
    if st.session_state.captured_frame is not None:
        frame     = st.session_state.captured_frame
        emotion   = st.session_state.current_emotion or "neutral"
        confidence = (st.session_state.emotion_result or {}).get("confidence", 0)

        display_frame = draw_emotion_overlay(frame.copy(), emotion, confidence)
        rgb_frame     = frame_to_rgb(display_frame)
        st.image(rgb_frame, caption="Captured frame with emotion overlay", use_container_width=True)
    else:
        # Placeholder before any capture
        st.markdown("""
        <div style="background:#1a1a1a; border:2px dashed #333; border-radius:12px;
                    height:300px; display:flex; align-items:center;
                    justify-content:center; flex-direction:column; gap:12px;">
            <div style="font-size:60px;">📷</div>
            <p style="color:#555; font-size:14px;">Webcam preview will appear here</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    countdown_placeholder = st.empty()

    # ── Big capture button ────────────────────────────────────
    capture_clicked = st.button(
        "🎯 Capture & Detect My Mood",
        use_container_width=True,
        key="capture_btn"
    )

    if capture_clicked:
        frame, cam_error = capture_countdown(countdown_placeholder, duration=5)

        if cam_error:
            countdown_placeholder.empty()
            st.error(f"Webcam error: {cam_error}")
            st.info("💡 Tip: Make sure no other app (Zoom, Teams) is using your webcam.")
        else:
            st.session_state.captured_frame = frame

            # Step 2: run emotion analysis
            with st.spinner("🧠 Analyzing your emotion... (first run may take 20–30 seconds while DeepFace loads)"):
                result = analyze_emotion(frame)

            st.session_state.emotion_result  = result
            st.session_state.current_emotion = result["emotion"]

            # Step 3: load movies if API key available
            if API_KEY:
                with st.spinner("🎬 Finding movies for your mood..."):
                    movies = load_movies_for_mood(result["emotion"], API_KEY)
                st.session_state.mood_movies  = movies
                st.session_state.show_movies  = True

            st.rerun()  # refresh page to show results


    # ── Manual mood override ──────────────────────────────────
    st.markdown("---")
    st.markdown("**Or pick your mood manually:**")

    mood_cols = st.columns(4)
    manual_moods = [
        ("😄", "happy"),
        ("😢", "sad"),
        ("😠", "angry"),
        ("😐", "neutral"),
        ("😲", "surprise"),
        ("😨", "fear"),
        ("🤢", "disgust"),
        ("🔥", "trending"),
    ]

    for i, (emoji, mood_name) in enumerate(manual_moods):
        col = mood_cols[i % 4]
        with col:
            if st.button(f"{emoji} {mood_name.capitalize()}", key=f"mood_{mood_name}"):
                # Simulate a result for manual selection
                st.session_state.current_emotion = mood_name if mood_name != "trending" else "neutral"
                st.session_state.emotion_result  = {
                    "success":    True,
                    "emotion":    mood_name if mood_name != "trending" else "neutral",
                    "confidence": 100.0,
                    "all_scores": {},
                    "error":      None
                }
                if API_KEY:
                    with st.spinner("Finding movies..."):
                        movies = load_movies_for_mood(
                            "neutral" if mood_name == "trending" else mood_name,
                            API_KEY
                        )
                    st.session_state.mood_movies = movies
                    st.session_state.show_movies = True
                st.rerun()


# ─────────────────────────────────────────
#  RIGHT COLUMN — emotion results
# ─────────────────────────────────────────
with right_col:
    if st.session_state.emotion_result is None:
        # Nothing detected yet
        st.markdown("### 🎭 Your Emotion Result")
        st.markdown("""
        <div style="background:#1a1a1a; border:2px dashed #333; border-radius:12px;
                    padding:40px; text-align:center; margin-top:8px;">
            <div style="font-size:60px; margin-bottom:16px;">🎭</div>
            <p style="color:#555; font-size:15px;">
                Capture your photo or pick a mood manually<br>to see your personalized recommendations
            </p>
        </div>
        """, unsafe_allow_html=True)

    else:
        result  = st.session_state.emotion_result
        emotion = st.session_state.current_emotion or "neutral"
        info    = get_mood_info(emotion)

        # ── Error from analysis ─────────────────────────────
        if not result["success"] and result["error"]:
            st.warning(f"⚠️ {result['error']}")
            st.info("Using neutral mood as fallback and showing trending movies.")

        # ── Main emotion card ───────────────────────────────
        st.markdown(f"""
        <div class="emotion-card">
            <div style="font-size:72px; line-height:1; margin-bottom:8px;">{info['emoji']}</div>
            <h2 style="font-size:36px; font-weight:900; color:#E50914; margin:4px 0;">
                {emotion.upper()}
            </h2>
            <p style="color:#aaa; font-size:14px; margin:4px 0;">
                Confidence: <strong style="color:white;">{result['confidence']:.1f}%</strong>
            </p>
            <p style="color:#ddd; font-size:15px; margin-top:12px; font-style:italic;">
                "{info['message']}"
            </p>
        </div>
        """, unsafe_allow_html=True)

        # ── Confidence bar ──────────────────────────────────
        if result["confidence"] > 0:
            st.markdown(f"**Detection confidence:** {result['confidence']:.1f}%")
            st.progress(float(min(result["confidence"] / 100, 1.0)))

        # ── All emotion scores bar chart ────────────────────
        if result.get("all_scores"):
            render_emotion_bars(result["all_scores"])

        # ── Recommended genre card ──────────────────────────
        st.markdown(f"""
        <div class="genre-card" style="margin-top:16px;">
            <p style="color:#888; font-size:12px; margin:0 0 6px 0; text-transform:uppercase;
                      letter-spacing:1px;">Recommended Genre</p>
            <h3 style="font-size:28px; font-weight:800; color:#4fc3f7; margin:0;">
                🎬 {info['genre']}
            </h3>
            <p style="color:#aaa; font-size:12px; margin-top:8px;">
                Based on your detected emotion
            </p>
        </div>
        """, unsafe_allow_html=True)

        # ── No API key warning ──────────────────────────────
        if not API_KEY:
            st.warning("🔑 No API key found. Go to the Recommendations page first and enter your TMDB token to see movie suggestions here.")


# ════════════════════════════════════════════════════════════════
#  MOVIE RECOMMENDATIONS SECTION (full width below both columns)
# ════════════════════════════════════════════════════════════════
if st.session_state.show_movies and st.session_state.mood_movies:
    emotion  = st.session_state.current_emotion or "neutral"
    info     = get_mood_info(emotion)
    movies   = st.session_state.mood_movies

    st.markdown("---")
    st.markdown(f"""
    <div style="margin: 16px 0 12px 0;">
        <h2 style="font-size:28px; font-weight:800; color:white; border-left:4px solid #E50914;
                   padding-left:12px; margin:0;">
            {info['emoji']} {info['genre']} picks for your mood
        </h2>
        <p style="color:#888; font-size:13px; margin-top:6px; padding-left:16px;">
            Curated just for how you're feeling right now
        </p>
    </div>
    """, unsafe_allow_html=True)

    if isinstance(movies, dict) and "error" in movies:
        st.error(f"Could not load movies: {movies['error']}")
    else:
        render_movie_cards(movies, num_cols=4)

    # Reset button
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄 Detect Again", use_container_width=False):
        for key in ["captured_frame", "emotion_result", "mood_movies",
                    "current_emotion", "show_movies"]:
            st.session_state[key] = None if key != "show_movies" else False
        st.rerun()

# ─── Footer ─────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#555; font-size:12px; padding:10px 0;">
    Emotion detection powered by <span style="color:#E50914;">DeepFace</span> &
    <span style="color:#E50914;">OpenCV</span> — Movie data by TMDB
</div>
""", unsafe_allow_html=True)