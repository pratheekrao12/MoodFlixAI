# utils/tmdb_api.py
# This file handles ALL communication with the TMDB API.
# Other pages will import functions from here.

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import time
from functools import wraps
from threading import Lock

# --- Base URLs ---
BASE_URL = "https://api.themoviedb.org/3"
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"  # w500 = poster size

def get_headers(api_key):
    """
    Returns the authorization headers needed for every TMDB request.
    api_key = your Read Access Token from TMDB
    """
    return {
        "accept": "application/json",
        "Authorization": f"Bearer {api_key}"
    }


# --- Networking helpers: session with retries and a tiny in-memory TTL cache ---
_SESSION = None
_SESSION_LOCK = Lock()

def _make_session():
    """Create a requests Session with retry/backoff for transient errors."""
    s = requests.Session()
    retries = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET", "POST"]),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retries)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s


def _get_session():
    global _SESSION
    if _SESSION is None:
        with _SESSION_LOCK:
            if _SESSION is None:
                _SESSION = _make_session()
    return _SESSION


# Simple in-memory cache with TTL to avoid repeated requests when users toggle UI quickly.
# Keys are small tuples describing the request. This is intentionally tiny and beginner-friendly.
_CACHE = {}
_CACHE_LOCK = Lock()
CACHE_TTL = 30  # seconds

def _cache_get(key):
    with _CACHE_LOCK:
        entry = _CACHE.get(key)
        if not entry:
            return None
        ts, value = entry
        if time.time() - ts > CACHE_TTL:
            # expired
            del _CACHE[key]
            return None
        return value

def _cache_set(key, value):
    with _CACHE_LOCK:
        _CACHE[key] = (time.time(), value)


def _safe_get(url, headers=None, params=None, timeout=8, cache_key=None):
    """Perform a GET using the shared session, with timeout and optional caching.

    Returns the response JSON on success, or raises an exception for the caller to handle.
    """
    if cache_key is not None:
        cached = _cache_get(cache_key)
        if cached is not None:
            return cached

    session = _get_session()
    resp = session.get(url, headers=headers, params=(params or {}), timeout=timeout)
    # Note: Retry logic is handled by the session's adapter
    resp.raise_for_status()
    data = resp.json()

    if cache_key is not None:
        _cache_set(cache_key, data)

    return data

def fetch_trending_movies(api_key, page=1):
    """
    Fetches this week's trending movies from TMDB.
    Returns a list of movie dictionaries, or empty list if error.
    """
    url = f"{BASE_URL}/trending/movie/week"
    params = {"page": page}
    
    cache_key = ("trending", page)
    try:
        data = _safe_get(url, headers=get_headers(api_key), params=params, timeout=8, cache_key=cache_key)
        return data.get("results", [])
    except requests.exceptions.ConnectionError:
        return {"error": "No internet connection. Please check your network."}
    except requests.exceptions.Timeout:
        return {"error": "Request timed out. TMDB might be slow right now."}
    except requests.exceptions.HTTPError as e:
        code = getattr(e.response, 'status_code', None)
        if code == 401:
            return {"error": "Invalid API key. Please check your TMDB token."}
        return {"error": f"TMDB returned an error (status {code})."}
    except Exception as e:
        return {"error": f"Something went wrong: {e}"}

def search_movies(api_key, query, page=1):
    """
    Searches TMDB for movies matching the query string.
    Returns list of movie results, or error dict.
    """
    url = f"{BASE_URL}/search/movie"
    params = {"query": query, "page": page, "include_adult": False}
    
    cache_key = ("search", query, page)
    try:
        data = _safe_get(url, headers=get_headers(api_key), params=params, timeout=8, cache_key=cache_key)
        return data.get("results", [])
    except requests.exceptions.ConnectionError:
        return {"error": "No internet connection."}
    except requests.exceptions.HTTPError as e:
        code = getattr(e.response, 'status_code', None)
        if code == 401:
            return {"error": "Invalid API key. Please check your TMDB token."}
        return {"error": "Search failed. Try again in a moment."}
    except Exception as e:
        return {"error": f"Something went wrong: {e}"}

def fetch_movies_by_genre(api_key, genre_id, page=1):
    """
    Fetches popular movies filtered by a specific genre ID.
    Genre IDs are defined in the GENRE_MAP below.
    """
    url = f"{BASE_URL}/discover/movie"
    params = {
        "with_genres": genre_id,
        "sort_by": "popularity.desc",
        "page": page,
        "include_adult": False,
        "vote_count.gte": 100  # only show movies with enough votes
    }
    
    cache_key = ("genre", genre_id, page)
    try:
        data = _safe_get(url, headers=get_headers(api_key), params=params, timeout=8, cache_key=cache_key)
        return data.get("results", [])
    except requests.exceptions.ConnectionError:
        return {"error": "No internet connection."}
    except requests.exceptions.HTTPError as e:
        code = getattr(e.response, 'status_code', None)
        if code == 401:
            return {"error": "Invalid API key. Please check your TMDB token."}
        return {"error": "Could not fetch by genre right now. Please try again."}
    except Exception as e:
        return {"error": f"Could not fetch by genre: {e}"}

def fetch_movie_details(api_key, movie_id):
    """
    Fetches full details for a single movie by its TMDB ID.
    Used to get runtime, tagline, and other extras.
    """
    url = f"{BASE_URL}/movie/{movie_id}"
    
    cache_key = ("details", movie_id)
    try:
        data = _safe_get(url, headers=get_headers(api_key), timeout=8, cache_key=cache_key)
        return data
    except requests.exceptions.ConnectionError:
        return {"error": "No internet connection."}
    except requests.exceptions.HTTPError as e:
        code = getattr(e.response, 'status_code', None)
        if code == 404:
            return {"error": "Movie not found."}
        if code == 401:
            return {"error": "Invalid API key. Please check your TMDB token."}
        return {"error": "Could not load movie details right now."}
    except Exception as e:
        return {"error": f"Could not load movie details: {e}"}

# --- Genre map: name → TMDB genre ID ---
# This is the complete list from TMDB. We'll use this for the filter dropdown.
GENRE_MAP = {
    "Action":        28,
    "Adventure":     12,
    "Animation":     16,
    "Comedy":        35,
    "Crime":         80,
    "Documentary":   99,
    "Drama":         18,
    "Fantasy":       14,
    "Horror":        27,
    "Mystery":       9648,
    "Romance":       10749,
    "Sci-Fi":        878,
    "Thriller":      53,
}

def get_poster_url(poster_path):
    """
    Builds the full image URL from a poster_path string returned by TMDB.
    If poster_path is None, returns a placeholder image URL.
    """
    if poster_path:
        return f"{IMAGE_BASE_URL}{poster_path}"
    else:
        # A neutral placeholder so cards don't break when poster is missing
        return "https://via.placeholder.com/500x750/1f1f1f/E50914?text=No+Poster"

def get_year(release_date):
    """
    Safely extracts the 4-digit year from a release_date string like '2024-06-15'.
    Returns 'N/A' if the date is missing or malformed.
    """
    try:
        return release_date[:4] if release_date else "N/A"
    except:
        return "N/A"

def get_rating_color(rating):
    """
    Returns a color hex code based on the movie's vote average score.
    Green = good, yellow = average, red = low.
    """
    if rating >= 7.5:
        return "#46d369"   # Netflix green
    elif rating >= 6.0:
        return "#f5c518"   # IMDb yellow
    else:
        return "#E50914"   # Red for low scores