# pages/03_analytics_dashboard.py
# Watch Analytics Dashboard — premium dark UI with Plotly charts.
# Uses realistic sample data so it works even without real watch history.

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys, os, random
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ─── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="MoodFlix — Analytics",
    page_icon="📊",
    layout="wide"
)

# ════════════════════════════════════════════════════════════════
#  THEME CONSTANTS  — one place to change all chart colors
# ════════════════════════════════════════════════════════════════
BG_PAGE    = "#141414"
BG_CARD    = "#1f1f1f"
BG_CARD2   = "#252525"
RED        = "#E50914"
RED_SOFT   = "#ff4d4d"
GOLD       = "#f5c518"
GREEN      = "#46d369"
BLUE       = "#4fc3f7"
PURPLE     = "#bb86fc"
TEAL       = "#00b4d8"
ORANGE     = "#ff9f1c"
TEXT_WHITE = "#ffffff"
TEXT_GREY  = "#aaaaaa"
TEXT_DIM   = "#555555"

CHART_BG   = "rgba(0,0,0,0)"          # transparent — sits on card bg
GRID_COLOR = "rgba(255,255,255,0.05)"
FONT_FAMILY = "Arial, sans-serif"

GENRE_COLORS = {
    "Action":      RED,
    "Comedy":      GOLD,
    "Drama":       BLUE,
    "Sci-Fi":      PURPLE,
    "Thriller":    ORANGE,
    "Horror":      "#ff6b6b",
    "Romance":     "#f48fb1",
    "Animation":   TEAL,
    "Documentary": GREEN,
    "Adventure":   "#ffcc02",
}

MOOD_COLORS = {
    "Happy":    GOLD,
    "Sad":      BLUE,
    "Angry":    RED,
    "Neutral":  TEXT_GREY,
    "Surprised":TEAL,
    "Fear":     PURPLE,
}


def _hex_to_rgba(hex_color, alpha=0.6):
    """Convert a hex color like #E50914 to an rgba(...) string for Plotly."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = ''.join(ch*2 for ch in hex_color)
    try:
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
    except ValueError:
        return f"rgba(255,255,255,{alpha})"
    return f"rgba({r},{g},{b},{alpha})"

# ─── Global CSS ─────────────────────────────────────────────────
st.markdown(f"""
<style>
    /* Hide default sidebar */
    [data-testid="stSidebar"] {{ display: none; }}
    [data-testid="collapsedControl"] {{ display: none; }}
    
    .stApp {{ background-color: {BG_PAGE}; }}
    h1,h2,h3,h4,p,li {{ color: {TEXT_WHITE} !important; }}
    label, .stMarkdown p {{ color: {TEXT_GREY} !important; }}

    /* Metric cards */
    .metric-card {{
        background: {BG_CARD};
        border-radius: 12px;
        padding: 20px 24px;
        border: 1px solid #2a2a2a;
        text-align: center;
        height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }}
    .metric-value {{
        font-size: 36px;
        font-weight: 900;
        color: {TEXT_WHITE};
        line-height: 1;
        margin-bottom: 4px;
    }}
    .metric-label {{
        font-size: 13px;
        color: {TEXT_GREY};
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    .metric-delta {{
        font-size: 12px;
        margin-top: 4px;
    }}
    .delta-up   {{ color: {GREEN}; }}
    .delta-down {{ color: {RED};   }}

    /* Section header */
    .section-header {{
        font-size: 20px;
        font-weight: 800;
        color: {TEXT_WHITE};
        border-left: 4px solid {RED};
        padding-left: 12px;
        margin: 28px 0 16px 0;
    }}

    /* Chart card wrapper */
    .chart-card {{
        background: {BG_CARD};
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #2a2a2a;
        margin-bottom: 16px;
    }}

    /* Insight card */
    .insight-card {{
        background: {BG_CARD2};
        border-radius: 10px;
        padding: 16px 20px;
        border-left: 3px solid {RED};
        margin-bottom: 12px;
    }}
    .insight-title {{
        font-size: 14px;
        font-weight: 700;
        color: {TEXT_WHITE};
        margin-bottom: 4px;
    }}
    .insight-body {{
        font-size: 13px;
        color: {TEXT_GREY};
        line-height: 1.5;
    }}

    /* Top movie row */
    .top-movie-row {{
        display: flex;
        align-items: center;
        gap: 14px;
        background: {BG_CARD2};
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 8px;
        border: 1px solid #2a2a2a;
    }}
    .top-movie-rank {{
        font-size: 22px;
        font-weight: 900;
        color: {RED};
        width: 30px;
        text-align: center;
    }}
    .top-movie-title {{
        flex: 1;
        font-size: 14px;
        font-weight: 600;
        color: {TEXT_WHITE};
    }}
    .top-movie-genre {{
        font-size: 12px;
        color: {TEXT_GREY};
    }}
    .top-movie-rating {{
        font-size: 13px;
        color: {GOLD};
        font-weight: bold;
    }}

    div[data-testid="stSelectbox"] label {{ color: {TEXT_GREY} !important; }}
    .stSelectbox > div > div {{
        background-color: #2a2a2a !important;
        color: white !important;
    }}
</style>
""", unsafe_allow_html=True)

# ─── Back to Home Navigation ────────────────────────────────────
if st.button("🏠 Back to Home", use_container_width=False):
    st.switch_page("app.py")
st.markdown("---")

# ─── Sample Data Generator ────────────────────────────────────────

@st.cache_data   # cache so data doesn't re-randomize on every click
def generate_sample_data():
    random.seed(42)   # fixed seed = same data every time

    genres      = list(GENRE_COLORS.keys())
    moods       = list(MOOD_COLORS.keys())
    movie_names = [
        "Inception", "The Dark Knight", "Interstellar", "Parasite",
        "Dune", "Avengers: Endgame", "The Shawshank Redemption",
        "Get Out", "Everything Everywhere", "Oppenheimer",
        "The Batman", "Spider-Man: No Way Home", "Top Gun: Maverick",
        "Avatar: The Way of Water", "Black Panther", "Joker",
        "1917", "Ford v Ferrari", "The Irishman", "Knives Out",
        "Tenet", "Soul", "Luca", "Turning Red", "Encanto",
        "No Time to Die", "Shang-Chi", "Eternals", "Doctor Strange",
        "Thor: Love and Thunder", "The Menu", "Glass Onion",
        "Nope", "Barbarian", "Pearl", "The Whale", "Tar",
        "Aftersun", "The Banshees", "All Quiet on the Western Front"
    ]

    # ── 90-day watch history ──────────────────────────────────
    records = []
    today   = datetime.today()

    for i in range(90):
        date = today - timedelta(days=i)
        # Weekends get more watches (realistic)
        is_weekend  = date.weekday() >= 5
        num_watches = random.choices([0, 1, 2, 3], weights=[3, 4, 2, 1] if not is_weekend
                                                             else [1, 3, 3, 2])[0]
        for _ in range(num_watches):
            genre  = random.choices(genres, weights=[20,15,18,12,10,8,7,5,3,2])[0]
            mood   = random.choices(moods,  weights=[30,15,12,25,10,8])[0]
            rating = round(random.uniform(5.5, 9.8), 1)
            runtime = random.randint(85, 180)
            records.append({
                "date":       date.date(),
                "day_of_week":date.strftime("%A"),
                "week":       date.strftime("%Y-W%U"),
                "month":      date.strftime("%b"),
                "title":      random.choice(movie_names),
                "genre":      genre,
                "mood":       mood,
                "rating":     rating,
                "runtime_min":runtime,
            })

    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"])
    return df

df = generate_sample_data()

# ── Pre-compute summary stats ─────────────────────────────────
total_watched     = len(df)
total_hours       = round(df["runtime_min"].sum() / 60, 1)
avg_rating        = round(df["rating"].mean(), 2)
fav_genre         = df["genre"].value_counts().idxmax()
fav_mood          = df["mood"].value_counts().idxmax()
this_week         = df[df["date"] >= datetime.today() - timedelta(days=7)]
last_week         = df[(df["date"] >= datetime.today() - timedelta(days=14)) &
                       (df["date"] <  datetime.today() - timedelta(days=7))]
week_count        = len(this_week)
week_delta        = week_count - len(last_week)
unique_genres     = df["genre"].nunique()


# ════════════════════════════════════════════════════════════════
#  CHART BUILDER FUNCTIONS
#  Each function returns a Plotly figure. Clean and reusable.
# ════════════════════════════════════════════════════════════════

def base_layout(fig, title="", height=360):
    """Applies the dark Netflix theme to any Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(color=TEXT_WHITE, size=15, family=FONT_FAMILY),
                   x=0.01, xanchor="left"),
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font=dict(color=TEXT_GREY, family=FONT_FAMILY),
        height=height,
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT_GREY, size=11)),
        xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR,
                   tickfont=dict(color=TEXT_GREY)),
        yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR,
                   tickfont=dict(color=TEXT_GREY)),
    )
    return fig


def build_weekly_bar():
    """Bar chart — movies watched per day over the last 30 days."""
    last30   = df[df["date"] >= datetime.today() - timedelta(days=30)]
    daily    = last30.groupby("date").size().reset_index(name="count")
    daily    = daily.sort_values("date")

    fig = go.Figure(go.Bar(
        x=daily["date"],
        y=daily["count"],
        marker=dict(
            color=daily["count"],
            colorscale=[[0, "#2a0a0a"], [0.5, "#8b0000"], [1.0, RED]],
            showscale=False
        ),
        hovertemplate="<b>%{x|%b %d}</b><br>Movies: %{y}<extra></extra>",
    ))
    fig = base_layout(fig, "Daily Watch Activity — Last 30 Days", height=280)
    fig.update_xaxes(tickformat="%b %d", nticks=10)
    fig.update_yaxes(tickvals=[0,1,2,3], title_text="")
    return fig


def build_genre_pie():
    """Donut chart — genre distribution."""
    genre_counts = df["genre"].value_counts().reset_index()
    genre_counts.columns = ["genre", "count"]

    colors = [GENRE_COLORS.get(g, TEXT_GREY) for g in genre_counts["genre"]]

    fig = go.Figure(go.Pie(
        labels=genre_counts["genre"],
        values=genre_counts["count"],
        hole=0.55,
        marker=dict(colors=colors, line=dict(color=BG_PAGE, width=2)),
        textfont=dict(color=TEXT_WHITE, size=11),
        hovertemplate="<b>%{label}</b><br>%{value} movies (%{percent})<extra></extra>",
    ))
    fig.add_annotation(
        text=f"<b>{total_watched}</b><br><span style='font-size:11px'>movies</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=18, color=TEXT_WHITE, family=FONT_FAMILY)
    )
    fig = base_layout(fig, "Genre Distribution", height=340)
    fig.update_layout(showlegend=True,
                      legend=dict(orientation="v", x=1.02, y=0.5))
    fig.update_traces(textposition="inside", textinfo="percent")
    return fig


def build_mood_bar():
    """Horizontal bar — mood distribution."""
    mood_counts = df["mood"].value_counts().reset_index()
    mood_counts.columns = ["mood", "count"]
    mood_counts = mood_counts.sort_values("count")

    colors = [MOOD_COLORS.get(m, TEXT_GREY) for m in mood_counts["mood"]]

    fig = go.Figure(go.Bar(
        x=mood_counts["count"],
        y=mood_counts["mood"],
        orientation="h",
        marker=dict(color=colors, opacity=0.9),
        text=mood_counts["count"],
        textposition="outside",
        textfont=dict(color=TEXT_WHITE, size=12),
        hovertemplate="<b>%{y}</b>: %{x} sessions<extra></extra>",
    ))
    fig = base_layout(fig, "Mood When Watching", height=300)
    fig.update_xaxes(showgrid=True)
    fig.update_yaxes(showgrid=False)
    return fig


def build_rating_trend():
    """Line chart — 7-day rolling average rating over time."""
    daily_rating = (
        df.groupby("date")["rating"]
          .mean()
          .reset_index()
          .sort_values("date")
    )
    daily_rating["rolling_avg"] = (
        daily_rating["rating"].rolling(window=7, min_periods=1).mean().round(2)
    )

    fig = go.Figure()

    # Raw dots (light)
    fig.add_trace(go.Scatter(
        x=daily_rating["date"], y=daily_rating["rating"],
        mode="markers",
        marker=dict(color=RED, size=4, opacity=0.4),
        name="Daily avg",
        hovertemplate="%{x|%b %d}: %{y:.1f}⭐<extra></extra>",
    ))

    # Rolling line (bright)
    fig.add_trace(go.Scatter(
        x=daily_rating["date"], y=daily_rating["rolling_avg"],
        mode="lines",
        line=dict(color=GOLD, width=2.5),
        name="7-day avg",
        hovertemplate="%{x|%b %d}: %{y:.2f}⭐ (7d avg)<extra></extra>",
    ))

    fig.add_hline(y=7.5, line_dash="dot", line_color=GREEN)
    fig.add_annotation(x=daily_rating["date"].min(), y=7.5, text="Good (7.5)", showarrow=False, font=dict(color=GREEN, size=10), yshift=10)

    fig = base_layout(fig, "Rating Trend — 90 Days", height=300)
    fig.update_yaxes(range=[4, 10.5], title_text="Avg Rating")
    return fig


def build_genre_rating_bubble():
    """Bubble chart — genre vs average rating vs watch count."""
    grp = df.groupby("genre").agg(
        avg_rating=("rating",     "mean"),
        count     =("title",      "count"),
        avg_runtime=("runtime_min","mean")
    ).reset_index()

    colors = [GENRE_COLORS.get(g, TEXT_GREY) for g in grp["genre"]]

    fig = go.Figure(go.Scatter(
        x=grp["avg_rating"],
        y=grp["count"],
        mode="markers+text",
        marker=dict(
            size=grp["avg_runtime"] / 6,   # bubble size = avg runtime
            color=colors,
            opacity=0.85,
            line=dict(width=1, color=BG_PAGE)
        ),
        text=grp["genre"],
        textposition="top center",
        textfont=dict(color=TEXT_WHITE, size=10),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Avg rating: %{x:.1f}⭐<br>"
            "Movies watched: %{y}<br>"
            "Bubble size = avg runtime<extra></extra>"
        ),
    ))
    fig = base_layout(fig, "Genre — Rating vs Watch Count (bubble = avg runtime)", height=360)
    fig.update_xaxes(title_text="Average Rating", range=[5, 10])
    fig.update_yaxes(title_text="Movies Watched")
    return fig


def build_heatmap():
    """Activity heatmap — hour-of-day vs day-of-week (simulated)."""
    days_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    hours      = list(range(8, 25))   # 8 AM to midnight

    # Simulate realistic viewing patterns
    random.seed(42)
    z = []
    for day in days_order:
        is_weekend = day in ["Saturday","Sunday"]
        row = []
        for h in hours:
            # Peak hours: 8–10 PM on weekdays, broader on weekends
            if is_weekend:
                base = 3 if 14 <= h <= 23 else 1
            else:
                base = 4 if 19 <= h <= 22 else (2 if 7 <= h <= 9 else 1)
            row.append(max(0, base + random.randint(-1, 2)))
        z.append(row)

    fig = go.Figure(go.Heatmap(
        z=z,
        x=[f"{h}:00" for h in hours],
        y=days_order,
        colorscale=[[0, BG_CARD2], [0.3, "#5c0a0a"], [0.7, "#aa1111"], [1.0, RED]],
        showscale=True,
        colorbar=dict(
            tickfont=dict(color=TEXT_GREY),
            outlinewidth=0,
            thickness=12,
        ),
        hovertemplate="<b>%{y}</b> at <b>%{x}</b><br>Activity: %{z}<extra></extra>",
    ))
    fig = base_layout(fig, "Viewing Heatmap — Day × Hour", height=300)
    fig.update_xaxes(tickangle=-45, nticks=12)
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(margin=dict(l=10, r=40, t=40, b=10))
    return fig


def build_watch_time_line():
    """Stacked area — weekly watch time broken down by genre."""
    # Weekly counts per genre
    weekly = (
        df.groupby(["week","genre"])
          .size()
          .reset_index(name="count")
    )
    top_genres = df["genre"].value_counts().head(5).index.tolist()
    weekly     = weekly[weekly["genre"].isin(top_genres)]
    pivot      = weekly.pivot(index="week", columns="genre", values="count").fillna(0)
    pivot      = pivot.sort_index().tail(12)  # last 12 weeks

    fig = go.Figure()
    for genre in top_genres:
        if genre in pivot.columns:
            fig.add_trace(go.Scatter(
                x=pivot.index,
                y=pivot[genre],
                name=genre,
                mode="lines",
                stackgroup="one",
                line=dict(width=0.5),
                fillcolor=_hex_to_rgba(GENRE_COLORS.get(genre, TEXT_GREY), alpha=0.35),
                hovertemplate=f"<b>{genre}</b>: %{{y}} movies<extra></extra>",
            ))
    fig = base_layout(fig, "Weekly Watch Volume by Genre — Last 12 Weeks", height=300)
    fig.update_xaxes(tickangle=-30, nticks=12)
    fig.update_yaxes(title_text="Movies / Week")
    return fig


# ════════════════════════════════════════════════════════════════
#  AI INSIGHT GENERATOR
#  Creates natural-language sentences from the data.
#  Feels like AI — actually just smart string formatting.
# ════════════════════════════════════════════════════════════════

def generate_insights(df):
    insights = []

    # 1 — Binge pattern
    max_day   = df.groupby("date").size().idxmax()
    max_count = df.groupby("date").size().max()
    insights.append({
        "icon":  "🍿",
        "title": "Biggest Binge Day",
        "body":  f"You watched {max_count} movies on {max_day.strftime('%A, %d %b %Y')} — "
                 f"that's your personal record in the last 90 days!"
    })

    # 2 — Top genre
    top3 = df["genre"].value_counts().head(3)
    insights.append({
        "icon":  "🎭",
        "title": "Your Genre Personality",
        "body":  f"You gravitate heavily toward {top3.index[0]} ({top3.iloc[0]} watches), "
                 f"followed by {top3.index[1]} and {top3.index[2]}. "
                 f"A fan of {top3.index[0].lower()} through and through!"
    })

    # 3 — Mood-genre correlation
    top_mood = df["mood"].value_counts().idxmax()
    mood_df  = df[df["mood"] == top_mood]
    mood_genre = mood_df["genre"].value_counts().idxmax()
    insights.append({
        "icon":  "😊",
        "title": "Mood Watching Pattern",
        "body":  f"When you feel {top_mood.lower()}, you most often reach for {mood_genre}. "
                 f"That combo appeared {len(mood_df)} times in the last 90 days."
    })

    # 4 — Rating habit
    high_rated = df[df["rating"] >= 8.0]
    insights.append({
        "icon":  "⭐",
        "title": "Quality Control",
        "body":  f"{len(high_rated)} of your {total_watched} watches rated 8.0 or above "
                 f"({round(len(high_rated)/total_watched*100)}%). "
                 f"You have high standards — average rating {avg_rating}⭐."
    })

    # 5 — Weekend vs weekday
    df_copy = df.copy()
    df_copy["is_weekend"] = df_copy["date"].dt.dayofweek >= 5
    wknd = df_copy[df_copy["is_weekend"]].shape[0]
    wkdy = df_copy[~df_copy["is_weekend"]].shape[0]
    dominant = "weekend watcher" if wknd > wkdy else "weekday watcher"
    insights.append({
        "icon":  "📅",
        "title": "Weekend vs Weekday",
        "body":  f"You're a {dominant} — "
                 f"{wknd} movies on weekends vs {wkdy} on weekdays over 90 days. "
                 f"That's {round(wknd / max(wkdy,1) * 100)}% more weekend sessions!"
                 if wknd >= wkdy else
                 f"{wknd} movies on weekends vs {wkdy} on weekdays over 90 days."
    })

    # 6 — Watch time
    insights.append({
        "icon":  "⏱️",
        "title": "Total Screen Time",
        "body":  f"You've clocked {total_hours} hours of watch time in 90 days — "
                 f"that's {round(total_hours/90, 1)} hours per day on average. "
                 f"{'You might want a movie break!' if total_hours/90 > 3 else 'A healthy viewing balance!'}"
    })

    return insights


# ════════════════════════════════════════════════════════════════
#  TOP MOVIES LIST
# ════════════════════════════════════════════════════════════════

def get_top_movies(df, n=7):
    return (
        df.groupby(["title","genre"])["rating"]
          .mean()
          .reset_index()
          .sort_values("rating", ascending=False)
          .drop_duplicates("title")
          .head(n)
    )


# ════════════════════════════════════════════════════════════════
#  PAGE STARTS HERE
# ════════════════════════════════════════════════════════════════

# ─── Header ─────────────────────────────────────────────────────
st.markdown(f"""
<div style="padding:20px 0 4px 0; display:flex; align-items:center; gap:16px;">
    <div>
        <h1 style="font-size:42px; font-weight:900; color:{RED}; margin:0;">
            📊 Watch Analytics
        </h1>
        <p style="color:{TEXT_GREY}; margin-top:4px;">
            Your personal viewing intelligence — last 90 days
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── Time range filter ───────────────────────────────────────────
filter_col, _, info_col = st.columns([2, 4, 2])
with filter_col:
    time_range = st.selectbox(
        "Time range",
        ["Last 7 days", "Last 30 days", "Last 90 days"],
        index=2,
        label_visibility="collapsed"
    )
with info_col:
    st.markdown(
        f"<p style='text-align:right; color:{TEXT_DIM}; font-size:12px; padding-top:8px;'>"
        f"Sample data — 90 days • {total_watched} movies</p>",
        unsafe_allow_html=True
    )

# Apply time filter to dataframe
days_map = {"Last 7 days": 7, "Last 30 days": 30, "Last 90 days": 90}
cutoff   = datetime.today() - timedelta(days=days_map[time_range])
dff      = df[df["date"] >= cutoff]   # filtered df used in some charts

st.markdown("---")

# ════════════════════════════════════════════════════════════════
#  SECTION 1 — KPI METRIC CARDS (top row)
# ════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">At a Glance</div>', unsafe_allow_html=True)

m1, m2, m3, m4, m5, m6 = st.columns(6)

metrics = [
    (m1, "🎬", str(len(dff)),             "Movies Watched",    f"+{week_delta} this wk",  week_delta >= 0),
    (m2, "⏱️",  f"{round(dff['runtime_min'].sum()/60,1)}h", "Watch Time", "Total hours", True),
    (m3, "⭐",  f"{round(dff['rating'].mean(),1)}",          "Avg Rating", "Out of 10",  True),
    (m4, "🎭",  dff['genre'].value_counts().idxmax() if len(dff) else "—",
                                           "Top Genre",         "This period",            True),
    (m5, "😊",  dff['mood'].value_counts().idxmax() if len(dff) else "—",
                                           "Top Mood",          "When watching",          True),
    (m6, "🗓️",  str(dff['genre'].nunique() if len(dff) else 0),
                                           "Genres Explored",   f"of {len(GENRE_COLORS)} total", True),
]

for col, icon, value, label, delta, positive in metrics:
    delta_class = "delta-up" if positive else "delta-down"
    delta_arrow = "▲" if positive else "▼"
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size:22px; margin-bottom:2px;">{icon}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-delta {delta_class}">{delta}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  SECTION 2 — ACTIVITY & GENRE (row of 2 charts)
# ════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">Activity & Genre</div>', unsafe_allow_html=True)

col_act, col_genre = st.columns([3, 2], gap="medium")

with col_act:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(build_weekly_bar(), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_genre:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(build_genre_pie(), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  SECTION 3 — RATINGS & MOOD
# ════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">Ratings & Mood</div>', unsafe_allow_html=True)

col_rating, col_mood = st.columns([3, 2], gap="medium")

with col_rating:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(build_rating_trend(), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_mood:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(build_mood_bar(), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  SECTION 4 — HEATMAP + BUBBLE (full-width charts)
# ════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">Patterns & Deep Dive</div>', unsafe_allow_html=True)

st.markdown('<div class="chart-card">', unsafe_allow_html=True)
st.plotly_chart(build_heatmap(), use_container_width=True, config={"displayModeBar": False})
st.markdown('</div>', unsafe_allow_html=True)

col_bubble, col_stacked = st.columns([1, 1], gap="medium")

with col_bubble:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(build_genre_rating_bubble(), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_stacked:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(build_watch_time_line(), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  SECTION 5 — TOP MOVIES + AI INSIGHTS (side by side)
# ════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">Top Picks & AI Insights</div>', unsafe_allow_html=True)

col_top, col_insights = st.columns([1, 1], gap="large")

with col_top:
    st.markdown(f"<p style='color:{TEXT_GREY}; font-size:13px; margin-bottom:12px;'>"
                f"Your highest-rated watches</p>", unsafe_allow_html=True)

    top_movies = get_top_movies(dff)
    rank_colors = [RED, GOLD, GREEN] + [TEXT_DIM] * 10

    for idx, (_, row) in enumerate(top_movies.iterrows()):
        genre_color = GENRE_COLORS.get(row["genre"], TEXT_GREY)
        rank_color  = rank_colors[idx] if idx < len(rank_colors) else TEXT_DIM
        st.markdown(f"""
        <div class="top-movie-row">
            <div class="top-movie-rank" style="color:{rank_color};">#{idx+1}</div>
            <div>
                <div class="top-movie-title">{row['title']}</div>
                <div class="top-movie-genre" style="color:{genre_color};">
                    {row['genre']}
                </div>
            </div>
            <div class="top-movie-rating">⭐ {row['rating']:.1f}</div>
        </div>
        """, unsafe_allow_html=True)

with col_insights:
    st.markdown(f"<p style='color:{TEXT_GREY}; font-size:13px; margin-bottom:12px;'>"
                f"What your data says about you</p>", unsafe_allow_html=True)

    insights = generate_insights(df)
    for ins in insights:
        st.markdown(f"""
        <div class="insight-card">
            <div class="insight-title">{ins['icon']} {ins['title']}</div>
            <div class="insight-body">{ins['body']}</div>
        </div>
        """, unsafe_allow_html=True)


# ─── Footer ─────────────────────────────────────────────────────
st.markdown("---")
st.markdown(f"""
<div style="text-align:center; color:{TEXT_DIM}; font-size:12px; padding:12px 0;">
    Analytics powered by <span style="color:{RED};">MoodFlix AI</span> —
    Sample data for demonstration purposes
</div>
""", unsafe_allow_html=True)