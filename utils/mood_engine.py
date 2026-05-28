# utils/mood_engine.py
# Handles all emotion detection using DeepFace + OpenCV.
# The page file will import functions from here.

import cv2
import numpy as np

# Webcam and analysis tuning
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
ANALYSIS_MAX_WIDTH = 320

# Mood → Genre mapping
# When a mood is detected, we look up which genre to recommend
MOOD_TO_GENRE = {
    "happy":    {"genre": "Comedy",    "emoji": "😄", "genre_id": 35,   "message": "You're glowing! Let's keep those laughs coming."},
    "sad":      {"genre": "Drama",     "emoji": "😢", "genre_id": 18,   "message": "Feeling low? A good drama might help you feel seen."},
    "angry":    {"genre": "Action",    "emoji": "😠", "genre_id": 28,   "message": "Channel that energy into some epic action movies!"},
    "neutral":  {"genre": "Trending",  "emoji": "😐", "genre_id": None, "message": "Cool and composed — let's check what's trending."},
    "surprise": {"genre": "Sci-Fi",    "emoji": "😲", "genre_id": 878,  "message": "Wide-eyed? Sci-Fi will take that feeling further!"},
    "fear":     {"genre": "Thriller",  "emoji": "😨", "genre_id": 53,   "message": "Feeling tense? Lean into it with a great thriller."},
    "disgust":  {"genre": "Comedy",    "emoji": "🤢", "genre_id": 35,   "message": "Let's flip that mood with something funny!"},
}

def capture_single_frame():
    """
    Opens the webcam for ONE frame, captures it, and immediately closes.
    Returns the frame as a numpy array, or None if webcam fails.
    This approach is safer than keeping webcam open in Streamlit.
    """
    cap = cv2.VideoCapture(0)  # 0 = default webcam

    if not cap.isOpened():
        return None, "Could not open webcam. Check if it is connected and not used by another app."

    # Lower resolution speeds up capture and still works well for a single-frame selfie.
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    # Read a couple frames to let auto-exposure settle without extra lag.
    for _ in range(2):
        cap.read()

    ret, frame = cap.read()
    cap.release()  # ALWAYS release immediately

    if not ret or frame is None:
        return None, "Webcam opened but could not read a frame. Try again."

    return frame, None  # frame, error_message


def _resize_for_analysis(frame, max_width=ANALYSIS_MAX_WIDTH):
    """Resize the frame for faster DeepFace processing while preserving the full image shape."""
    height, width = frame.shape[:2]
    if width <= max_width:
        return frame
    scale = max_width / float(width)
    new_size = (max_width, int(height * scale))
    return cv2.resize(frame, new_size, interpolation=cv2.INTER_LINEAR)


def analyze_emotion(frame):
    """
    Runs DeepFace emotion analysis on a single frame.
    Returns a result dict with emotion, confidence, and all scores.
    DeepFace is imported INSIDE this function so the app loads fast
    even if DeepFace is slow to import.
    """
    try:
        from deepface import DeepFace

        # Resize the frame before analysis to reduce DeepFace latency.
        # We keep the original frame for display/overlay elsewhere.
        analysis_frame = _resize_for_analysis(frame)

        # DeepFace expects BGR (which is what OpenCV gives us — no conversion needed)
        # enforce_detection=False means it won't crash if no face found
        result = DeepFace.analyze(
            analysis_frame,
            actions=["emotion"],
            enforce_detection=False,
            silent=True  # suppress verbose console output
        )

        # DeepFace returns a list — take the first (most confident) face
        if isinstance(result, list):
            result = result[0]

        dominant_emotion = result.get("dominant_emotion", "neutral").lower()
        emotion_scores   = result.get("emotion", {})

        # Get confidence of the dominant emotion (as a percentage)
        confidence = emotion_scores.get(dominant_emotion, 0)

        # Normalize: DeepFace sometimes returns values 0-100 or 0-1
        if confidence <= 1.0:
            confidence = confidence * 100

        return {
            "success":    True,
            "emotion":    dominant_emotion,
            "confidence": round(confidence, 1),
            "all_scores": emotion_scores,
            "error":      None
        }

    except Exception as e:
        error_msg = str(e)

        # Give friendlier messages for common DeepFace errors
        if "No face detected" in error_msg or "Face could not be detected" in error_msg:
            friendly = "No face detected in the frame. Make sure your face is clearly visible and well-lit."
        elif "cannot import" in error_msg.lower() or "module" in error_msg.lower():
            friendly = "DeepFace is not installed correctly. Run: pip install deepface tf-keras"
        else:
            friendly = f"Emotion analysis failed: {error_msg}"

        return {
            "success":    False,
            "emotion":    "neutral",
            "confidence": 0,
            "all_scores": {},
            "error":      friendly
        }


def draw_emotion_overlay(frame, emotion, confidence):
    """
    Draws a text overlay on the captured frame showing the detected emotion.
    Returns the modified frame (still as numpy array).
    """
    # Try to detect face and draw a rectangle around it
    try:
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        gray   = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces  = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (229, 9, 20), 2)  # Netflix red box
    except:
        pass  # face box is cosmetic — don't crash if it fails

    # Overlay bar at the bottom
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, frame.shape[0] - 60), (frame.shape[1], frame.shape[0]), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    emoji_map = MOOD_TO_GENRE
    mood_info  = emoji_map.get(emotion, {})
    label      = f"{mood_info.get('emoji','?')} {emotion.upper()}  |  {confidence:.0f}% confident"

    cv2.putText(
        frame, label,
        (10, frame.shape[0] - 20),
        cv2.FONT_HERSHEY_SIMPLEX, 0.7,
        (255, 255, 255), 2, cv2.LINE_AA
    )

    return frame


def frame_to_rgb(frame):
    """Converts OpenCV BGR frame to RGB for display in Streamlit."""
    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)


def get_mood_info(emotion):
    """
    Returns the genre, emoji, genre_id, and message for a detected emotion.
    Falls back to 'neutral' if emotion is not in our map.
    """
    return MOOD_TO_GENRE.get(emotion.lower(), MOOD_TO_GENRE["neutral"])