# pages/04_spoiler_blocker.py
# Spoiler Blocker — AI-style spoiler detection and censoring.
# Uses keyword + regex pattern matching with weighted scoring.
# No heavy ML models — lightweight, fast, demo-ready.

import streamlit as st
import re
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ─── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="MoodFlix — Spoiler Blocker",
    page_icon="🚫",
    layout="wide"
)

# ════════════════════════════════════════════════════════════════
#  THEME
# ════════════════════════════════════════════════════════════════
RED       = "#E50914"
RED_DARK  = "#8b0000"
GOLD      = "#f5c518"
GREEN     = "#46d369"
BG_PAGE   = "#141414"
BG_CARD   = "#1f1f1f"
BG_CARD2  = "#252525"
TEXT_W    = "#ffffff"
TEXT_G    = "#aaaaaa"
TEXT_D    = "#555555"

# ─── CSS ────────────────────────────────────────────────────────
st.markdown(f"""
<style>
    /* Hide default sidebar */
    [data-testid="stSidebar"] {{ display: none; }}
    [data-testid="collapsedControl"] {{ display: none; }}
    
    .stApp {{ background-color: {BG_PAGE}; }}
    h1,h2,h3,h4 {{ color: {TEXT_W} !important; }}
    p, label, .stMarkdown p {{ color: {TEXT_G} !important; }}

    /* ── text area ── */
    .stTextArea textarea {{
        background-color: #1a1a1a !important;
        color: {TEXT_W} !important;
        border: 1px solid #333 !important;
        border-radius: 8px !important;
        font-size: 15px !important;
        line-height: 1.7 !important;
    }}
    .stTextArea textarea:focus {{
        border-color: {RED} !important;
        box-shadow: 0 0 0 2px {RED}33 !important;
    }}

    /* ── buttons ── */
    .stButton > button {{
        background-color: {RED};
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: 700;
        font-size: 15px;
        padding: 10px 24px;
        width: 100%;
    }}
    .stButton > button:hover {{
        background-color: #b20710;
        color: white;
    }}

    /* ── warning banner ── */
    .spoiler-banner {{
        background: linear-gradient(90deg, {RED_DARK}cc, #2a0000cc);
        border: 1px solid {RED};
        border-radius: 10px;
        padding: 18px 22px;
        display: flex;
        align-items: center;
        gap: 16px;
        margin: 16px 0;
    }}
    .banner-icon  {{ font-size: 36px; flex-shrink:0; }}
    .banner-title {{ font-size: 18px; font-weight: 800; color: {TEXT_W}; margin-bottom: 2px; }}
    .banner-body  {{ font-size: 13px; color: #ffaaaa; }}

    /* ── safe banner ── */
    .safe-banner {{
        background: linear-gradient(90deg, #003322cc, #004433cc);
        border: 1px solid {GREEN};
        border-radius: 10px;
        padding: 18px 22px;
        display: flex;
        align-items: center;
        gap: 16px;
        margin: 16px 0;
    }}
    .safe-title {{ font-size: 18px; font-weight: 800; color: {GREEN}; margin-bottom: 2px; }}
    .safe-body  {{ font-size: 13px; color: #aaffcc; }}

    /* ── result text panel ── */
    .result-panel {{
        background: {BG_CARD};
        border-radius: 10px;
        padding: 24px;
        border: 1px solid #2a2a2a;
        font-size: 15px;
        line-height: 1.8;
        color: {TEXT_W};
        min-height: 120px;
        margin-top: 8px;
    }}

    /* ── blurred spoiler span ── */
    .spoiler-blur {{
        background: #E5091488;
        border-radius: 3px;
        padding: 1px 4px;
        filter: blur(5px);
        user-select: none;
        cursor: pointer;
        transition: filter 0.3s;
        display: inline;
    }}
    .spoiler-blur:hover  {{ filter: blur(0px); }}

    /* ── revealed spoiler span ── */
    .spoiler-reveal {{
        background: {RED}44;
        border: 1px solid {RED}88;
        border-radius: 3px;
        padding: 1px 4px;
        color: #ffcccc;
        display: inline;
    }}

    /* ── hit badge ── */
    .hit-badge {{
        display: inline-block;
        background: {RED}22;
        border: 1px solid {RED}55;
        color: {RED};
        border-radius: 12px;
        padding: 3px 10px;
        font-size: 12px;
        font-weight: 600;
        margin: 3px 4px;
    }}
    .hit-badge-med {{
        background: {GOLD}22;
        border-color: {GOLD}55;
        color: {GOLD};
    }}
    .hit-badge-low {{
        background: #55555522;
        border-color: #55555555;
        color: {TEXT_G};
    }}

    /* ── section header ── */
    .section-header {{
        font-size: 18px;
        font-weight: 800;
        color: {TEXT_W};
        border-left: 4px solid {RED};
        padding-left: 12px;
        margin: 24px 0 12px 0;
    }}

    /* ── info card ── */
    .info-card {{
        background: {BG_CARD2};
        border-radius: 8px;
        padding: 14px 18px;
        border: 1px solid #2a2a2a;
        margin-bottom: 10px;
    }}
    .info-card-title {{
        font-size: 13px;
        font-weight: 700;
        color: {TEXT_W};
        margin-bottom: 4px;
    }}
    .info-card-body  {{ font-size: 12px; color: {TEXT_G}; line-height: 1.5; }}

    /* ── confidence meter colors ── */
    .stProgress > div > div {{ background-color: {RED}; }}

    /* ── sample button strip ── */
    div[data-testid="column"] .stButton > button {{
        background-color: {BG_CARD2};
        border: 1px solid #333;
        font-size: 13px;
        font-weight: 500;
        padding: 8px 12px;
        border-radius: 6px;
        color: {TEXT_W};
    }}
    div[data-testid="column"] .stButton > button:hover {{
        border-color: {RED};
        color: {RED};
        background-color: {BG_CARD2};
    }}
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  Back to Home Navigation
# ════════════════════════════════════════════════════════
if st.button("🏠 Back to Home", use_container_width=False):
    st.switch_page("app.py")
st.markdown("---")


# ════════════════════════════════════════════════════════
#  SPOILER DETECTION ENGINE
#  Three layers: keywords → patterns → score weighting.
#  Each entry is (term, weight, category).
#  weight 3 = heavy spoiler, 2 = moderate, 1 = mild.
# ════════════════════════════════════════════════════════════════

SPOILER_KEYWORDS = [
    # ── Character fate (weight 3) ──────────────────────────────
    ("dies",              3, "Character Fate"),
    ("dead",              3, "Character Fate"),
    ("killed",            3, "Character Fate"),
    ("kills",             3, "Character Fate"),
    ("murder",            3, "Character Fate"),
    ("murdered",          3, "Character Fate"),
    ("sacrifice",         3, "Character Fate"),
    ("sacrifices himself",3, "Character Fate"),
    ("sacrifices herself",3, "Character Fate"),
    ("death",             3, "Character Fate"),
    ("dies at the end",   3, "Character Fate"),
    ("executed",          3, "Character Fate"),
    ("commits suicide",   3, "Character Fate"),
    ("shot dead",         3, "Character Fate"),

    # ── Plot twists (weight 3) ──────────────────────────────────
    ("plot twist",        3, "Plot Twist"),
    ("twist ending",      3, "Plot Twist"),
    ("twist is",          3, "Plot Twist"),
    ("the twist",         3, "Plot Twist"),
    ("wasn't real",       3, "Plot Twist"),
    ("it was all a dream",3, "Plot Twist"),
    ("reveals that",      3, "Plot Twist"),
    ("turns out",         3, "Plot Twist"),
    ("turns out to be",   3, "Plot Twist"),
    ("all along",         3, "Plot Twist"),
    ("was actually",      3, "Plot Twist"),
    ("secretly",          3, "Plot Twist"),
    ("true identity",     3, "Plot Twist"),

    # ── Identity reveals (weight 3) ────────────────────────────
    ("identity reveal",   3, "Identity Reveal"),
    ("is actually",       3, "Identity Reveal"),
    ("unmasked",          3, "Identity Reveal"),
    ("is the villain",    3, "Identity Reveal"),
    ("is the killer",     3, "Identity Reveal"),
    ("was the spy",       3, "Identity Reveal"),
    ("real father",       3, "Identity Reveal"),
    ("real mother",       3, "Identity Reveal"),
    ("was a clone",       3, "Identity Reveal"),
    ("was a robot",       3, "Identity Reveal"),
    ("traitor",           3, "Identity Reveal"),
    ("betrays",           3, "Identity Reveal"),
    ("betrayed",          3, "Identity Reveal"),
    ("double agent",      3, "Identity Reveal"),

    # ── Ending descriptions (weight 2) ─────────────────────────
    ("ending",            2, "Ending"),
    ("final scene",       2, "Ending"),
    ("final act",         2, "Ending"),
    ("final battle",      2, "Ending"),
    ("final boss",        2, "Ending"),
    ("in the end",        2, "Ending"),
    ("climax",            2, "Ending"),
    ("resolution",        2, "Ending"),
    ("conclusion",        2, "Ending"),
    ("post-credit",       2, "Ending"),
    ("post credit",       2, "Ending"),
    ("after credits",     2, "Ending"),
    ("end credits",       2, "Ending"),
    ("mid-credit",        2, "Ending"),

    # ── Villain/hero reveals (weight 2) ────────────────────────
    ("villain",           2, "Villain/Hero"),
    ("murderer",          2, "Villain/Hero"),
    ("antagonist",        2, "Villain/Hero"),
    ("hero turns",        2, "Villain/Hero"),
    ("goes dark",         2, "Villain/Hero"),
    ("becomes evil",      2, "Villain/Hero"),
    ("redeemed",          2, "Villain/Hero"),
    ("redemption",        2, "Villain/Hero"),

    # ── Relationship reveals (weight 2) ────────────────────────
    ("gets married",      2, "Relationship"),
    ("breaks up",         2, "Relationship"),
    ("pregnant",          2, "Relationship"),
    ("survives",          2, "Relationship"),
    ("escapes",           2, "Relationship"),
    ("rescued",           2, "Relationship"),

    # ── Mild spoiler indicators (weight 1) ─────────────────────
    ("spoiler",           1, "Meta"),
    ("spoilers",          1, "Meta"),
    ("spoiler alert",     1, "Meta"),
    ("warning",           1, "Meta"),
    ("ruined",            1, "Meta"),
    ("gave away",         1, "Meta"),
    ("third act",         1, "Structure"),
    ("second act",        1, "Structure"),
    ("halfway through",   1, "Structure"),
    ("revealed",          1, "Structure"),
    ("flashback",         1, "Structure"),
    ("cliffhanger",       1, "Structure"),
]

# ── Regex patterns — catches phrases keywords miss ────────────
# Each tuple: (pattern, weight, category, friendly_label)
SPOILER_PATTERNS = [
    (r"\b(\w+)\s+was\s+behind\s+(it|everything|this)\b",         3, "Plot Twist",    "{0} was behind it"),
    (r"\b(\w+)\s+is\s+(revealed|exposed)\s+as\b",                3, "Identity Reveal","{0} is revealed"),
    (r"\bends\s+up\s+(dead|dying|killed|arrested|alone)\b",      3, "Character Fate", "ends up dead/arrested"),
    (r"\bwe\s+find\s+out\s+that\b",                              3, "Plot Twist",    "we find out that"),
    (r"\bit('s| is| was)\s+revealed\b",                          3, "Plot Twist",    "it is revealed"),
    (r"\b(the\s+)?(true\s+)?(killer|murderer|villain)\s+is\b",   3, "Identity Reveal","the killer is"),
    (r"\b(he|she|they)\s+(actually\s+)?(was|were|is|are)\s+(dead|alive|a ghost|a clone)\b", 3, "Twist", "was actually dead/alive"),
    (r"\bdoes(n't|not)?\s+(make\s+it|survive|live)\b",           3, "Character Fate", "doesn't make it"),
    (r"\b(shoots|stabs|poisons)\s+\w+",                          3, "Character Fate", "violent act"),
    (r"\bthe\s+real\s+(villain|killer|hero|identity)\b",         3, "Identity Reveal","the real villain"),
    (r"\b(survives|makes\s+it)\s+(by|in|at)\s+the\s+end\b",      2, "Ending",        "survives at the end"),
    (r"\bpost.credit\s+scene\s+(shows|reveals|features)\b",      2, "Ending",        "post-credit scene shows"),
    (r"\bthe\s+last\s+(scene|shot|frame|moment|minute)\b",       2, "Ending",        "the last scene"),
    (r"\b(happy|sad|bittersweet|dark|shocking)\s+ending\b",      2, "Ending",        "{0} ending"),
    (r"\b(i\s+)?didn't\s+see\s+that\s+coming\b",                 2, "Plot Twist",    "didn't see that coming"),
    (r"\bthe\s+whole\s+time\b",                                  2, "Plot Twist",    "the whole time"),
    (r"\bfrom\s+the\s+beginning\b",                              1, "Structure",     "from the beginning"),
    (r"\b(first|second|third)\s+(half|act|part)\b",              1, "Structure",     "act structure"),
]

# ── Sample texts for the demo buttons ─────────────────────────
SAMPLE_TEXTS = {
    "🔴 Heavy Spoilers": (
        "Okay so I have to talk about Avengers Endgame. Tony Stark dies at the end after "
        "snapping his fingers to defeat Thanos. He sacrifices himself to save the universe. "
        "Also Black Widow was killed earlier to get the Soul Stone. The plot twist is that "
        "they travel back in time using quantum tunnels, and the real villain turns out to "
        "be the past version of Thanos who found out about their plan. The final battle "
        "is absolutely insane. Post-credit scene shows Captain America in the past."
    ),
    "🟡 Mild Spoilers": (
        "Just watched Parasite. The ending was really shocking and I didn't see that coming. "
        "The third act takes a very dark turn and things escalate quickly. Some characters "
        "don't make it but I won't say who. The climax was tense. Overall a brilliant film "
        "with a surprising resolution. The second half is completely different from the first."
    ),
    "🟢 Spoiler Free": (
        "Parasite is one of the best films I've seen in years. Bong Joon-ho's direction is "
        "masterful, and every scene feels deliberate. The performances are outstanding across "
        "the board. The cinematography is stunning and the screenplay is incredibly tight. "
        "I'd recommend watching it completely blind — the less you know going in, the better. "
        "It deserved every Oscar it won. A true modern classic."
    ),
}


# ════════════════════════════════════════════════════════════════
#  DETECTION FUNCTIONS
# ════════════════════════════════════════════════════════════════

def detect_spoilers(text):
    """
    Runs all three detection layers on the input text.

    Returns a dict:
        confidence  — float 0–100 (spoiler score)
        hits        — list of dicts: {term, weight, category, start, end}
        level       — "none" | "low" | "moderate" | "high" | "extreme"
        summary     — human-readable sentence
    """
    if not text or not text.strip():
        return {"confidence": 0, "hits": [], "level": "none", "summary": "No text provided."}

    text_lower = text.lower()
    hits       = []
    seen_spans = []   # avoid double-counting overlapping matches

    def span_overlaps(start, end):
        """Check if this span overlaps any already-recorded span."""
        for s, e in seen_spans:
            if start < e and end > s:
                return True
        return False

    # ── Layer 1: keyword scan ─────────────────────────────────
    for keyword, weight, category in SPOILER_KEYWORDS:
        pattern = r'\b' + re.escape(keyword) + r'\b'
        for m in re.finditer(pattern, text_lower):
            if not span_overlaps(m.start(), m.end()):
                hits.append({
                    "term":     keyword,
                    "weight":   weight,
                    "category": category,
                    "start":    m.start(),
                    "end":      m.end(),
                    "display":  text[m.start():m.end()],  # original case
                })
                seen_spans.append((m.start(), m.end()))

    # ── Layer 2: regex pattern scan ───────────────────────────
    for pattern, weight, category, label in SPOILER_PATTERNS:
        for m in re.finditer(pattern, text_lower, re.IGNORECASE):
            if not span_overlaps(m.start(), m.end()):
                hits.append({
                    "term":     label,
                    "weight":   weight,
                    "category": category,
                    "start":    m.start(),
                    "end":      m.end(),
                    "display":  text[m.start():m.end()],
                })
                seen_spans.append((m.start(), m.end()))

    # ── Layer 3: weighted scoring ─────────────────────────────
    # Max theoretical score for a "clearly spoilery" text ~ 30 points
    # We map that to 100% using a sigmoid-style curve so score feels natural.
    raw_score = sum(h["weight"] for h in hits)

    # Diminishing returns: each extra hit matters less
    # Formula: confidence = 100 × (1 − e^(−raw/15))
    import math
    confidence = round(100 * (1 - math.exp(-raw_score / 15)), 1)
    confidence = min(confidence, 99.9)   # never show 100% — AI is never certain

    # ── Level label ───────────────────────────────────────────
    if confidence < 10:
        level = "none"
    elif confidence < 30:
        level = "low"
    elif confidence < 55:
        level = "moderate"
    elif confidence < 78:
        level = "high"
    else:
        level = "extreme"

    # ── Summary sentence ──────────────────────────────────────
    categories = list({h["category"] for h in hits})
    if level == "none":
        summary = "No spoiler signals detected. Looks safe to share!"
    elif level == "low":
        summary = (f"Minor spoiler indicators found ({', '.join(categories[:2])}). "
                   f"Might be fine, but tread carefully.")
    elif level == "moderate":
        summary = (f"Moderate spoiler content detected — {len(hits)} trigger(s) across "
                   f"{len(set(h['category'] for h in hits))} categories "
                   f"({', '.join(categories[:3])}).")
    elif level == "high":
        summary = (f"High spoiler risk! {len(hits)} triggers detected. "
                   f"Contains: {', '.join(categories[:4])}. "
                   f"Avoid sharing without a spoiler warning.")
    else:
        summary = (f"EXTREME spoiler content — {len(hits)} triggers. "
                   f"This text reveals major plot points including "
                   f"{', '.join(categories[:5])}. Do NOT share without consent!")

    return {
        "confidence": confidence,
        "hits":       sorted(hits, key=lambda x: x["start"]),
        "level":      level,
        "summary":    summary,
    }


def build_censored_html(text, hits, reveal=False):
    """
    Takes the original text and a list of hit spans.
    Returns an HTML string where spoiler spans are either
    blurred (reveal=False) or highlighted red (reveal=True).
    Non-spoiler text is rendered as plain escaped text.
    """
    if not hits:
        # No spoilers — just return text with line breaks
        safe = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return safe.replace("\n", "<br>")

    result    = []
    cursor    = 0
    span_class = "spoiler-reveal" if reveal else "spoiler-blur"
    hover_tip  = "" if reveal else ' title="Hover to reveal"'

    for hit in hits:
        start, end = hit["start"], hit["end"]

        # Text before this hit (safe)
        if cursor < start:
            chunk = text[cursor:start]
            chunk = chunk.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            result.append(chunk.replace("\n", "<br>"))

        # The spoiler span itself
        word = text[start:end]
        word = word.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        result.append(f'<span class="{span_class}"{hover_tip}>{word}</span>')
        cursor = end

    # Any remaining safe text after the last hit
    if cursor < len(text):
        tail = text[cursor:]
        tail = tail.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        result.append(tail.replace("\n", "<br>"))

    return "".join(result)


def get_level_config(level):
    """Returns display color, icon, and label for each spoiler level."""
    return {
        "none":     {"color": GREEN,   "icon": "✅", "label": "SPOILER FREE",    "bar_color": GREEN},
        "low":      {"color": GOLD,    "icon": "🟡", "label": "LOW RISK",        "bar_color": GOLD},
        "moderate": {"color": "#ff9f1c","icon":"⚠️", "label": "MODERATE SPOILERS","bar_color": "#ff9f1c"},
        "high":     {"color": RED,     "icon": "🔴", "label": "HIGH SPOILER RISK","bar_color": RED},
        "extreme":  {"color": RED,     "icon": "💀", "label": "EXTREME SPOILERS", "bar_color": RED},
    }.get(level, {"color": TEXT_G, "icon": "❓", "label": "UNKNOWN", "bar_color": TEXT_G})


# ════════════════════════════════════════════════════════════════
#  SESSION STATE
# ════════════════════════════════════════════════════════════════
for key, val in {
    "reveal_spoilers": False,
    "last_result":     None,
    "last_text":       "",
}.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ════════════════════════════════════════════════════════════════
#  PAGE HEADER
# ════════════════════════════════════════════════════════════════
st.markdown(f"""
<div style="padding:20px 0 6px 0;">
    <h1 style="font-size:42px; font-weight:900; color:{RED}; margin:0;">
        🚫 Spoiler Blocker
    </h1>
    <p style="color:{TEXT_G}; margin-top:4px;">
        Paste any movie review or comment — AI scans for spoilers instantly
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ════════════════════════════════════════════════════════════════
#  MAIN LAYOUT
# ════════════════════════════════════════════════════════════════
input_col, result_col = st.columns([1, 1], gap="large")


# ─────────────────────────────────────
#  LEFT — input + controls
# ─────────────────────────────────────
with input_col:
    st.markdown('<div class="section-header">Paste Text to Analyze</div>', unsafe_allow_html=True)

    # ── Sample text loader ────────────────────────────────────
    st.markdown(f"<p style='font-size:13px; color:{TEXT_G}; margin-bottom:6px;'>"
                f"Try a sample or paste your own text below:</p>", unsafe_allow_html=True)

    sample_cols = st.columns(3)
    for i, (label, sample_text) in enumerate(SAMPLE_TEXTS.items()):
        with sample_cols[i]:
            if st.button(label, key=f"sample_{i}"):
                st.session_state.last_text       = sample_text
                st.session_state.reveal_spoilers = False
                st.session_state.last_result     = None
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Main text area ────────────────────────────────────────
    user_text = st.text_area(
        "Your text",
        value=st.session_state.last_text,
        height=260,
        placeholder=(
            "Paste a movie review, Reddit comment, WhatsApp message, "
            "or anything you want to check for spoilers...\n\n"
            "Example:\n"
            "\"I can't believe Tony Stark dies at the end. The plot twist "
            "where the villain turns out to be his mentor was shocking!\""
        ),
        label_visibility="collapsed",
        key="text_input"
    )

    # Word / character counter
    word_count = len(user_text.split()) if user_text.strip() else 0
    char_count = len(user_text)
    st.markdown(
        f"<p style='font-size:11px; color:{TEXT_D}; text-align:right; margin-top:2px;'>"
        f"{word_count} words · {char_count} characters</p>",
        unsafe_allow_html=True
    )

    # ── Action buttons ────────────────────────────────────────
    btn_col1, btn_col2 = st.columns([3, 2])

    with btn_col1:
        analyze_clicked = st.button("🔍 Analyze for Spoilers", key="analyze_btn")

    with btn_col2:
        if st.button("🗑️ Clear", key="clear_btn"):
            st.session_state.last_text       = ""
            st.session_state.last_result     = None
            st.session_state.reveal_spoilers = False
            st.rerun()

    # Run detection when button is clicked
    if analyze_clicked and user_text.strip():
        st.session_state.last_text       = user_text
        st.session_state.last_result     = detect_spoilers(user_text)
        st.session_state.reveal_spoilers = False
        st.rerun()
    elif analyze_clicked:
        st.warning("Please paste some text before analyzing.")

    # ── How it works (sidebar-style info cards) ────────────────
    st.markdown('<div class="section-header">How It Works</div>', unsafe_allow_html=True)

    for title, body in [
        ("Layer 1 — Keyword Scan",
         "60+ spoiler keywords with weight scores (dies, kills, betrays, twist...). "
         "Each match adds to the risk score."),
        ("Layer 2 — Pattern Recognition",
         "Regex patterns catch multi-word phrases like 'turns out to be', "
         "'was actually dead', or 'the killer is'."),
        ("Layer 3 — Weighted Scoring",
         "Hits are scored by severity (mild=1, moderate=2, heavy=3). "
         "A confidence % is calculated — never 100%, because AI is never certain."),
    ]:
        st.markdown(f"""
        <div class="info-card">
            <div class="info-card-title">🔬 {title}</div>
            <div class="info-card-body">{body}</div>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────
#  RIGHT — results panel
# ─────────────────────────────────────
with result_col:
    st.markdown('<div class="section-header">Analysis Results</div>', unsafe_allow_html=True)

    result = st.session_state.last_result

    # ── Placeholder when nothing analyzed yet ─────────────────
    if result is None:
        st.markdown(f"""
        <div style="background:{BG_CARD}; border:2px dashed #333; border-radius:12px;
                    padding:48px 24px; text-align:center; margin-top:8px;">
            <div style="font-size:56px; margin-bottom:16px;">🔍</div>
            <p style="color:{TEXT_G}; font-size:15px; margin:0;">
                Paste text on the left and click<br>
                <strong style="color:{TEXT_W};">Analyze for Spoilers</strong><br>
                to see results here
            </p>
        </div>
        """, unsafe_allow_html=True)

    else:
        confidence = result["confidence"]
        level      = result["level"]
        hits       = result["hits"]
        summary    = result["summary"]
        cfg        = get_level_config(level)

        # ── Warning / Safe banner ─────────────────────────────
        if level in ("high", "extreme"):
            st.markdown(f"""
            <div class="spoiler-banner">
                <div class="banner-icon">🚨</div>
                <div>
                    <div class="banner-title">{cfg['label']}</div>
                    <div class="banner-body">{summary}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        elif level == "moderate":
            st.markdown(f"""
            <div class="spoiler-banner" style="background:linear-gradient(90deg,#5a3a0099,#2a1a0099);
                         border-color:{GOLD};">
                <div class="banner-icon">⚠️</div>
                <div>
                    <div class="banner-title" style="color:{GOLD};">{cfg['label']}</div>
                    <div class="banner-body" style="color:#ffe4aa;">{summary}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        elif level == "low":
            st.markdown(f"""
            <div class="spoiler-banner" style="background:linear-gradient(90deg,#2a2a0099,#1a1a0099);
                         border-color:{GOLD}88;">
                <div class="banner-icon">🟡</div>
                <div>
                    <div class="banner-title" style="color:{GOLD};">{cfg['label']}</div>
                    <div class="banner-body" style="color:#eee8aa;">{summary}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        else:
            st.markdown(f"""
            <div class="safe-banner">
                <div class="banner-icon">✅</div>
                <div>
                    <div class="safe-title">{cfg['label']}</div>
                    <div class="safe-body">{summary}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # ── Confidence meter ──────────────────────────────────
        st.markdown(f"""
        <div style="display:flex; align-items:center; justify-content:space-between; margin:16px 0 4px 0;">
            <span style="font-size:13px; color:{TEXT_G}; font-weight:600;">
                Spoiler Confidence Score
            </span>
            <span style="font-size:22px; font-weight:900; color:{cfg['color']};">
                {confidence:.1f}%
            </span>
        </div>
        """, unsafe_allow_html=True)
        st.progress(confidence / 100)

        # ── Hit badges by category ────────────────────────────
        if hits:
            st.markdown(f"<p style='font-size:12px; color:{TEXT_G}; margin-top:12px;'>"
                        f"Detected triggers ({len(hits)} total):</p>", unsafe_allow_html=True)

            badges_html = ""
            seen_terms  = set()
            for h in sorted(hits, key=lambda x: -x["weight"]):
                term = h["term"].lower()
                if term in seen_terms:
                    continue
                seen_terms.add(term)
                if h["weight"] == 3:
                    cls = "hit-badge"
                elif h["weight"] == 2:
                    cls = "hit-badge hit-badge-med"
                else:
                    cls = "hit-badge hit-badge-low"
                badges_html += f'<span class="{cls}">{h["display"] or h["term"]}</span>'

            st.markdown(f'<div style="margin-bottom:12px;">{badges_html}</div>',
                        unsafe_allow_html=True)

        # ── Category breakdown ────────────────────────────────
        if hits:
            from collections import Counter
            cat_counts = Counter(h["category"] for h in hits)
            cat_str    = " · ".join(
                f'<span style="color:{TEXT_W}; font-weight:600;">{cat}</span> '
                f'<span style="color:{TEXT_D};">×{cnt}</span>'
                for cat, cnt in cat_counts.most_common()
            )
            st.markdown(
                f'<p style="font-size:12px; color:{TEXT_G}; margin-bottom:16px;">'
                f'Categories: {cat_str}</p>',
                unsafe_allow_html=True
            )

        # ── Censored / revealed text panel ───────────────────
        st.markdown('<div class="section-header" style="margin-top:0;">Processed Text</div>',
                    unsafe_allow_html=True)

        if hits:
            reveal_col, _ = st.columns([2, 3])
            with reveal_col:
                reveal_label = "👁️ Hide Spoilers" if st.session_state.reveal_spoilers else "👁️ Reveal Spoilers"
                if st.button(reveal_label, key="reveal_btn"):
                    st.session_state.reveal_spoilers = not st.session_state.reveal_spoilers
                    st.rerun()

        reveal     = st.session_state.reveal_spoilers
        html_text  = build_censored_html(
            st.session_state.last_text, hits, reveal=reveal
        )

        tip = ""
        if hits and not reveal:
            tip = (f"<p style='font-size:11px; color:{TEXT_D}; margin-bottom:6px;'>"
                   f"💡 Hover over blurred words to peek. Click Reveal Spoilers to show all.</p>")

        st.markdown(
            f"{tip}<div class='result-panel'>{html_text}</div>",
            unsafe_allow_html=True
        )

        # ── Share safety verdict ──────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        safe_to_share = level in ("none", "low")
        verdict_color = GREEN if safe_to_share else RED
        verdict_text  = "✅ Safe to share" if safe_to_share else "❌ Not safe to share without spoiler warning"
        st.markdown(
            f'<div style="text-align:center; background:{BG_CARD2}; border-radius:8px; '
            f'padding:14px; border:1px solid {verdict_color}44;">'
            f'<span style="font-size:16px; font-weight:700; color:{verdict_color};">'
            f'{verdict_text}</span></div>',
            unsafe_allow_html=True
        )


# ════════════════════════════════════════════════════════════════
#  BOTTOM — stats strip (shown after any analysis)
# ════════════════════════════════════════════════════════════════
if st.session_state.last_result:
    st.markdown("---")
    result = st.session_state.last_result
    hits   = result["hits"]

    s1, s2, s3, s4 = st.columns(4)
    heavy    = sum(1 for h in hits if h["weight"] == 3)
    moderate = sum(1 for h in hits if h["weight"] == 2)
    mild     = sum(1 for h in hits if h["weight"] == 1)
    cats     = len(set(h["category"] for h in hits))

    for col, icon, value, label, color in [
        (s1, "💀", str(heavy),    "Heavy triggers",    RED),
        (s2, "⚠️",  str(moderate), "Moderate triggers", GOLD),
        (s3, "🟡",  str(mild),    "Mild triggers",     TEXT_G),
        (s4, "📂",  str(cats),    "Categories hit",    "#4fc3f7"),
    ]:
        with col:
            st.markdown(f"""
            <div style="background:{BG_CARD}; border-radius:10px; padding:16px;
                        text-align:center; border:1px solid #2a2a2a;">
                <div style="font-size:22px;">{icon}</div>
                <div style="font-size:28px; font-weight:900; color:{color};">{value}</div>
                <div style="font-size:12px; color:{TEXT_G}; text-transform:uppercase;
                            letter-spacing:0.4px;">{label}</div>
            </div>
            """, unsafe_allow_html=True)

# ─── Footer ─────────────────────────────────────────────────────
st.markdown("---")
st.markdown(f"""
<div style="text-align:center; color:{TEXT_D}; font-size:12px; padding:10px 0;">
    MoodFlix <span style="color:{RED};">Spoiler Blocker</span> —
    keyword + regex NLP · no external APIs · runs fully offline
</div>
""", unsafe_allow_html=True)