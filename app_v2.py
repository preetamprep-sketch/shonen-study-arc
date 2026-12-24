from streamlit_local_storage import LocalStorage
import json
from google import genai
from spellchecker import SpellChecker
import textwrap
import time
import streamlit as st
from supabase import create_client
from fpdf import FPDF
from datetime import date, time as dt_time, datetime
import secrets
import io

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Shonen Study Arc — Created by Preetam Pawar",
    page_icon="logo.png",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ---------- CINEMATIC SHONEN STUDY ARC INTRO ----------

if "intro_done" not in st.session_state:
    st.session_state.intro_done = False

if not st.session_state.intro_done:

    splash_html = """
    <style>
    /* Full-screen cinematic intro */
    .arc-splash {
        position: relative;
        isolation: isolate;
        overflow: hidden;
        min-height: 88vh;
        width: 100%;
        box-sizing: border-box;
        border: 1px solid rgba(246, 196, 83, .38);
        border-radius: 28px;
        padding: 54px 22px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        background:
            radial-gradient(ellipse at 50% 42%, rgba(25, 65, 91, .56), transparent 42%),
            radial-gradient(ellipse at 18% 15%, rgba(20, 120, 145, .18), transparent 35%),
            radial-gradient(ellipse at 85% 80%, rgba(176, 116, 29, .18), transparent 38%),
            linear-gradient(145deg, #050914 0%, #0B1424 48%, #070A13 100%);
        box-shadow: 0 24px 80px rgba(0, 0, 0, .48),
                    inset 0 0 70px rgba(103, 213, 232, .045);
        animation: arcIntroFade 1.3s ease both, arcIntroGlow 8s ease-in-out infinite alternate;
    }
    .arc-splash::before {
        content: "";
        position: absolute;
        z-index: -1;
        width: min(72vw, 650px);
        aspect-ratio: 1;
        border: 1px solid rgba(103, 213, 232, .18);
        border-radius: 50%;
        box-shadow: 0 0 0 24px rgba(103,213,232,.025),
                    0 0 0 58px rgba(246,196,83,.025),
                    0 0 65px rgba(103,213,232,.10);
        animation: arcOrbit 28s linear infinite;
    }
    .arc-splash::after {
        content: "";
        position: absolute;
        z-index: -1;
        inset: 0;
        opacity: .25;
        background-image:
            radial-gradient(2px 2px at 12% 22%, #D9F6FF 50%, transparent 60%),
            radial-gradient(2px 2px at 82% 17%, #F6D78A 50%, transparent 60%),
            radial-gradient(1.5px 1.5px at 75% 72%, #D9F6FF 50%, transparent 60%),
            radial-gradient(2px 2px at 22% 78%, #F6D78A 50%, transparent 60%),
            radial-gradient(1px 1px at 54% 12%, #FFFFFF 50%, transparent 60%);
        background-size: 310px 260px;
        animation: arcStars 18s linear infinite alternate;
        pointer-events: none;
    }
    .arc-emblem {
        width: 76px;
        height: 76px;
        display: grid;
        place-items: center;
        margin-bottom: 24px;
        border: 1px solid rgba(246,196,83,.7);
        border-radius: 22px;
        color: #F8D477;
        font-family: Georgia, serif;
        font-size: 32px;
        font-weight: 800;
        background: linear-gradient(145deg, rgba(246,196,83,.16), rgba(103,213,232,.08));
        box-shadow: 0 0 34px rgba(246,196,83,.16), inset 0 0 18px rgba(255,255,255,.04);
        animation: arcEmblemIn 1.2s .15s both, arcFloat 5s 1.5s ease-in-out infinite;
    }
    .arc-eyebrow {
        color: #8DE4F0 !important;
        font-family: Arial, sans-serif;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 5px;
        margin: 0 0 18px;
        text-transform: uppercase;
        animation: arcRise .9s .25s both;
    }
    .arc-title {
        color: #FFFFFF !important;
        font-family: Georgia, "Times New Roman", serif;
        font-size: clamp(48px, 9vw, 88px);
        font-weight: 900;
        letter-spacing: clamp(5px, 1.2vw, 12px);
        line-height: 1.05;
        margin: 0;
        text-shadow: 0 0 24px rgba(255,255,255,.14), 0 0 55px rgba(103,213,232,.17);
        animation: arcRise 1s .4s both;
    }
    .arc-subtitle {
        color: #F6C453 !important;
        font-family: Georgia, "Times New Roman", serif;
        font-size: clamp(27px, 5vw, 49px);
        font-weight: 800;
        letter-spacing: clamp(3px, .8vw, 8px);
        line-height: 1.15;
        margin: 5px 0 22px;
        text-shadow: 0 0 25px rgba(246,196,83,.2);
        animation: arcRise 1s .55s both;
    }
    .arc-line {
        width: 150px;
        height: 2px;
        margin: 4px 0 24px;
        border-radius: 99px;
        background: linear-gradient(90deg, transparent, #67D5E8, #F6C453, transparent);
        box-shadow: 0 0 18px rgba(103,213,232,.5);
        animation: arcLineGrow 1.3s .75s both;
    }
    .arc-quote {
        color: #F5F7FB !important;
        font-size: clamp(17px, 2.6vw, 23px);
        font-weight: 800;
        letter-spacing: 3px;
        margin: 0 0 12px;
        animation: arcRise 1s .75s both;
    }
    .arc-tagline {
        color: #C3D0DF !important;
        font-size: 11px;
        letter-spacing: 3px;
        font-weight: 600;
        animation: arcRise 1s .9s both;
    }
    .arc-creator-wrap {
        margin-top: 52px;
        padding: 17px 30px 16px;
        border: 1px solid rgba(246,196,83,.28);
        border-radius: 16px;
        background: rgba(8, 15, 28, .58);
        box-shadow: 0 12px 36px rgba(0,0,0,.2);
        backdrop-filter: blur(8px);
        animation: arcRise 1s 1.05s both;
    }
    .arc-creator-label {
        color: #AFC0D2 !important;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 4px;
        margin: 0 0 8px;
    }
    .arc-creator-name {
        color: #F8D477 !important;
        font-family: Georgia, "Times New Roman", serif;
        font-size: clamp(20px, 3vw, 27px);
        font-weight: 800;
        letter-spacing: 3px;
        margin: 0;
        text-shadow: 0 0 20px rgba(246,196,83,.2);
    }
    .arc-version {
        color: #9EADBF !important;
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 2.5px;
        margin-top: 24px;
        animation: arcRise 1s 1.2s both;
    }
    @keyframes arcIntroFade {
        from { opacity: 0; transform: scale(.985); }
        to { opacity: 1; transform: scale(1); }
    }
    @keyframes arcIntroGlow {
        from { box-shadow: 0 24px 70px rgba(0,0,0,.42), inset 0 0 50px rgba(103,213,232,.025); }
        to { box-shadow: 0 24px 85px rgba(0,0,0,.5), inset 0 0 80px rgba(246,196,83,.055); }
    }
    @keyframes arcOrbit { to { transform: rotate(360deg); } }
    @keyframes arcStars { from { transform: translateY(0); } to { transform: translateY(-18px); } }
    @keyframes arcEmblemIn {
        from { opacity: 0; transform: translateY(18px) scale(.8); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @keyframes arcFloat { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-7px); } }
    @keyframes arcRise {
        from { opacity: 0; transform: translateY(18px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes arcLineGrow { from { opacity: 0; transform: scaleX(.1); } to { opacity: 1; transform: scaleX(1); } }
    @media (max-width: 600px) {
        .arc-splash { min-height: 82vh; padding: 38px 15px; border-radius: 20px; }
        .arc-eyebrow { letter-spacing: 2.5px; }
        .arc-tagline { letter-spacing: 1.5px; }
        .arc-creator-wrap { margin-top: 38px; padding: 15px 20px; }
        .arc-version { line-height: 1.8; letter-spacing: 1.3px; }
    }
    @media (prefers-reduced-motion: reduce) {
        .arc-splash, .arc-splash::before, .arc-splash::after,
        .arc-emblem, .arc-eyebrow, .arc-title, .arc-subtitle,
        .arc-line, .arc-quote, .arc-tagline, .arc-creator-wrap, .arc-version {
            animation: none !important;
        }
    }
    </style>

    <div class="arc-splash">
        <div class="arc-emblem">SA</div>
        <div class="arc-eyebrow">✦ THE ULTIMATE STUDY EXPERIENCE ✦</div>
        <h1 class="arc-title">SHONEN</h1>
        <h2 class="arc-subtitle">STUDY ARC</h2>
        <div class="arc-line"></div>
        <div class="arc-quote">RISE ABOVE DISTRACTIONS</div>
        <div class="arc-tagline">FOCUS&nbsp;&nbsp; • &nbsp;&nbsp;DISCIPLINE&nbsp;&nbsp; • &nbsp;&nbsp;EXCELLENCE</div>

        <div class="arc-creator-wrap">
            <div class="arc-creator-label">DESIGNED &amp; CREATED BY</div>
            <div class="arc-creator-name">PREETAM PAWAR</div>
        </div>

        <div class="arc-version">YOUR JOURNEY. YOUR DISCIPLINE. YOUR LEGACY.</div>
    </div>
    """

    st.markdown(textwrap.dedent(splash_html), unsafe_allow_html=True)

    time.sleep(6)
    st.session_state.intro_done = True
    st.rerun()

# ---------- GEMINI AI CONNECTION ----------

GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY", "")

gemini_client = (
    genai.Client(api_key=GEMINI_API_KEY)
    if GEMINI_API_KEY else None
)

def ask_gemini(prompt):

    if gemini_client is None:
        return "Gemini API key is missing. Please check Streamlit Secrets."

    models = [
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash",
        "gemini-2.5-flash-lite"
    ]

    for model in models:
        try:
            response = gemini_client.models.generate_content(
                model=model,
                contents=prompt
            )

            if response.text:
                return response.text

        except Exception:
            continue

    return "AI could not generate a response. Please check your Gemini API access and model availability."

# ---------- END GEMINI CONNECTION ----------
# ---------- END INTRO ----------
# 2. DESIGN
# --------------------------------------------------

st.markdown("""
<style>
/* SHONEN STUDY ARC — CINEMATIC NIGHT THEME */
:root {
    --arc-bg: #080B14;
    --arc-panel: #111827;
    --arc-panel-2: #172235;
    --arc-border: rgba(148, 163, 184, .22);
    --arc-text: #F4F7FB;
    --arc-muted: #B7C2D2;
    --arc-gold: #F6C453;
    --arc-cyan: #67D5E8;
}

/* Deep midnight background with slow, subtle colour movement */
.stApp {
    background:
        radial-gradient(ellipse at 12% 8%, rgba(36, 91, 125, .23), transparent 34%),
        radial-gradient(ellipse at 88% 18%, rgba(133, 85, 27, .18), transparent 32%),
        linear-gradient(145deg, #080B14 0%, #0B1220 48%, #090D18 100%);
    background-size: 140% 140%;
    animation: arcAtmosphere 24s ease-in-out infinite alternate;
    color: var(--arc-text) !important;
}
@keyframes arcAtmosphere {
    0% { background-position: 0% 0%; }
    100% { background-position: 100% 100%; }
}
.block-container {
    max-width: 1220px;
    padding-top: 2.2rem;
    padding-bottom: 4rem;
}

/* Consistent readable typography */
html, body, [class*="css"], .stApp,
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    color: var(--arc-text);
}
h1, h2, h3, h4, h5, h6 {
    color: #F8D477 !important;
    letter-spacing: .2px;
}
h1 { font-weight: 800 !important; }
h2, h3 { font-weight: 700 !important; }
p, li, label, .stCaption, [data-testid="stCaptionContainer"] {
    color: #E1E8F1 !important;
}
small, .small-note, [data-testid="stWidgetHelp"] {
    color: var(--arc-muted) !important;
}
a, a:visited { color: var(--arc-cyan) !important; }

/* Main panels and cards */
.arc-card, [data-testid="stMetric"], [data-testid="stForm"],
[data-testid="stExpander"], [data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(17, 24, 39, .88);
    border: 1px solid var(--arc-border);
    border-radius: 18px;
}
.arc-card {
    padding: 20px;
    text-align: center;
    min-height: 112px;
    box-shadow: 0 12px 35px rgba(0,0,0,.18);
}
.arc-card h2 { margin: 0; font-size: 32px; }
.arc-card h3 { font-size: 15px; margin-top: 8px; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101A2A 0%, #0B1220 100%);
    border-right: 1px solid rgba(103, 213, 232, .18);
}
section[data-testid="stSidebar"] * {
    color: #EDF4FC !important;
}

/* Text inputs, number inputs, date/time fields and dropdowns */
.stTextInput input, .stNumberInput input, .stDateInput input,
.stTimeInput input, .stTextArea textarea,
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea {
    background: #101B2B !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #40516A !important;
    border-radius: 10px !important;
    caret-color: var(--arc-gold) !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder {
    color: #AAB7C8 !important;
    -webkit-text-fill-color: #AAB7C8 !important;
}
div[data-baseweb="select"] > div {
    background: #101B2B !important;
    color: #FFFFFF !important;
    border-color: #40516A !important;
    border-radius: 10px !important;
}
div[data-baseweb="select"] span, div[data-baseweb="select"] input {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
ul[data-testid="stSelectboxVirtualDropdown"], [role="listbox"],
li[role="option"], [data-baseweb="popover"] {
    background: #152238 !important;
    color: #FFFFFF !important;
}
li[role="option"]:hover { background: #263B58 !important; }
[data-testid="stRadio"] label, [data-testid="stCheckbox"] label {
    color: #EDF4FC !important;
}

/* Buttons — clear contrast and restrained glow */
div.stButton > button, div.stFormSubmitButton > button,
[data-testid="stDownloadButton"] button {
    background: linear-gradient(115deg, #E9B949 0%, #F6D77D 100%) !important;
    color: #111827 !important;
    border: 1px solid #F8D477 !important;
    border-radius: 11px !important;
    min-height: 44px;
    font-weight: 750 !important;
    transition: transform .18s ease, box-shadow .18s ease, filter .18s ease;
}
div.stButton > button p, div.stFormSubmitButton > button p,
[data-testid="stDownloadButton"] button p {
    color: #111827 !important;
    font-weight: 750 !important;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover,
[data-testid="stDownloadButton"] button:hover {
    transform: translateY(-2px);
    box-shadow: 0 7px 22px rgba(246, 196, 83, .22);
    filter: brightness(1.04);
}

/* Tables and data editor */
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {
    border: 1px solid var(--arc-border);
    border-radius: 12px;
    overflow: hidden;
}
[data-testid="stDataFrame"] *, [data-testid="stDataEditor"] * {
    color: #EDF4FC !important;
}

/* Metrics, dividers, alerts and expanders */
[data-testid="stMetricValue"] { color: #F8D477 !important; }
[data-testid="stMetricLabel"] { color: #D6E0EC !important; }
hr { border-color: rgba(148, 163, 184, .22) !important; }
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p {
    color: #F4F7FB !important;
}

/* Student ID panel */
.student-id {
    background: linear-gradient(120deg, #14253A, #172235);
    border: 1px solid rgba(246,196,83,.7);
    padding: 16px;
    border-radius: 14px;
    text-align: center;
    font-size: 22px;
    font-weight: 800;
    color: #F8D477 !important;
    letter-spacing: 2px;
    box-shadow: 0 8px 26px rgba(0,0,0,.2);
}
.small-note { color: #B7C2D2 !important; font-size: 13px; }

/* Respect reduced-motion settings */
@media (prefers-reduced-motion: reduce) {
    .stApp { animation: none; }
    div.stButton > button { transition: none; }
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Small reusable visual accents for the app's section headings
st.markdown("""
<style>
[data-testid="stMain"] h1 {
    text-shadow: 0 0 24px rgba(246, 196, 83, .13);
}
[data-testid="stMain"] h2 {
    padding-bottom: .35rem;
    border-bottom: 1px solid rgba(103, 213, 232, .18);
}
</style>
""", unsafe_allow_html=True)

# 3. SESSION STATE
# --------------------------------------------------


# --------------------------------------------------
# SESSION STATE DEFAULTS
# --------------------------------------------------

defaults = {
    "access_token": None,
    "refresh_token": None,
    "user_id": None,
    "user_email": None,
    "page": "Home",
    "is_guest": False,
    "auth_choice": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# --------------------------------------------------

# --------------------------------------------------
# 4. SUPABASE CONNECTION
# --------------------------------------------------

try:
    supabase_url = st.secrets["SUPABASE_URL"]
    supabase_key = st.secrets["SUPABASE_KEY"]

    supabase = create_client(supabase_url, supabase_key)

    localS = LocalStorage()

except Exception as e:
    st.error("Supabase connection failed.")
    st.write("Check your Streamlit Cloud Secrets.")
    st.code(str(e))
    st.stop()

LOGIN_STORAGE_KEY = "shonen_study_arc_session"

# Restore Supabase session after Streamlit reruns
if st.session_state.access_token and st.session_state.refresh_token:
    try:
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )

    except Exception:
        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.session_state.user_id = None
        st.session_state.user_email = None

# --------------------------------------------------

# 5. AUTHENTICATION HELPERS
# --------------------------------------------------


# --------------------------------------------------
# 5. AUTHENTICATION HELPERS
# --------------------------------------------------

def save_session(response):

    if response.user is None or response.session is None:
        return False

    st.session_state.user_id = response.user.id
    st.session_state.user_email = response.user.email

    st.session_state.access_token = response.session.access_token
    st.session_state.refresh_token = response.session.refresh_token

    st.session_state.is_guest = False
    st.session_state.auth_choice = None

    return True


def logout():

    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.user_id = None
    st.session_state.user_email = None

    st.session_state.is_guest = False
    st.session_state.auth_choice = None
    st.session_state.page = "Home"

    st.rerun()

# --------------------------------------------------


# --------------------------------------------------
# 7. PDF GENERATOR
# --------------------------------------------------

def clean_pdf_text(value):
    """Convert Markdown/LaTeX math into simple, readable textbook text."""
    import re

    text = str(value).replace("\t", "    ")

    # Remove display/inline math wrappers first.
    text = text.replace("$$", "").replace("$", "")
    text = text.replace(r"\(", "").replace(r"\)", "")
    text = text.replace(r"\[", "").replace(r"\]", "")

    # Common LaTeX commands -> student-friendly plain text.
    replacements = {
        r"\mathbb{R}": "real numbers",
        r"\neq": " is not equal to ",
        r"\ne": " is not equal to ",
        r"\geq": " is greater than or equal to ",
        r"\leq": " is less than or equal to ",
        r"\times": "x",
        r"\cdot": " x ",
        r"\div": "divided by",
        r"\pm": "plus or minus",
        r"\infty": "infinity",
        r"\in": " belongs to ",
        r"\implies": " therefore ",
        r"\Rightarrow": " therefore ",
        r"\rightarrow": "to",
        r"\pi": "pi",
        r"\sqrt": "square root of",
        r"\text{LHS}": "Left-Hand Side",
        r"\text{RHS}": "Right-Hand Side",
        r"\text{": "",
    }
    for old, replacement in replacements.items():
        text = text.replace(old, replacement)

    # Convert fractions such as \frac{5}{3} into 5/3.
    frac_pattern = re.compile(r"\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}")
    while frac_pattern.search(text):
        text = frac_pattern.sub(r"\1/\2", text)

    # Convert common powers into readable Unicode superscripts.
    superscript_map = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
    text = re.sub(
        r"\^\{([^{}]+)\}",
        lambda m: m.group(1).translate(superscript_map),
        text
    )
    text = re.sub(
        r"\^([0-9+\-])",
        lambda m: m.group(1).translate(superscript_map),
        text
    )
    text = text.replace(r"\_", "_")

    # Remove remaining LaTeX command names but keep their readable contents.
    text = re.sub(r"\\([A-Za-z]+)", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = text.replace(r"\,", " ").replace(r"\;", " ")
    text = text.replace(r"\!", "")
    text = text.replace(r"\%", "%")

    # Remove Markdown formatting markers (not the actual words).
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"__(.*?)__", r"\1", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.*?)(?<!\*)\*(?!\*)", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"~~(.*?)~~", r"\1", text)

    # Tidy leftover symbols and spacing.
    text = text.replace("∈", "belongs to")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = text.encode("latin-1", errors="replace").decode("latin-1")
    return text


def pdf_write_wrapped(pdf, value, line_height=6.5, font_style="", font_size=10.5,
                      color=(35, 35, 35), indent=0):
    """Write a paragraph inside the page margins and always reset the x position."""
    value = clean_pdf_text(value).strip()
    if not value:
        pdf.ln(2)
        return

    pdf.set_font("Arial", font_style, font_size)
    pdf.set_text_color(*color)
    pdf.set_x(pdf.l_margin + indent)
    available_width = pdf.w - pdf.r_margin - pdf.get_x()

    # Break only exceptionally long unspaced tokens. Normal words stay intact.
    safe_words = []
    for word in value.split():
        if pdf.get_string_width(word) <= available_width:
            safe_words.append(word)
            continue
        piece = ""
        for character in word:
            if piece and pdf.get_string_width(piece + character) > available_width:
                safe_words.append(piece)
                piece = character
            else:
                piece += character
        if piece:
            safe_words.append(piece)
    safe_text = " ".join(safe_words)

    # Explicitly return to the left margin after every paragraph. WORD mode
    # keeps ordinary words together and wraps them naturally at the margin.
    pdf.multi_cell(
        available_width,
        line_height,
        safe_text,
        align="L",
        new_x="LMARGIN",
        new_y="NEXT",
        wrapmode="WORD"
    )


def create_pdf(title, content):
    """Create a readable study PDF with Markdown-aware headings and lists."""
    import re

    class StudyPDF(FPDF):
        def header(self):
            self.set_fill_color(14, 24, 43)
            self.rect(0, 0, self.w, 18, "F")
            self.set_xy(self.l_margin, 5)
            self.set_font("Arial", "B", 9)
            self.set_text_color(255, 255, 255)
            self.cell(self.epw, 7, "SHONEN STUDY ARC", align="L")
            self.set_y(24)

        def footer(self):
            self.set_y(-16)
            self.set_draw_color(225, 225, 225)
            self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
            self.set_y(-13)
            self.set_font("Arial", "I", 8)
            self.set_text_color(115, 115, 115)
            self.cell(self.epw, 8, f"Created by Preetam Pawar  |  Page {self.page_no()}", align="C")

    pdf = StudyPDF(format="A4")
    pdf.set_margins(16, 27, 16)
    pdf.set_auto_page_break(auto=True, margin=22)
    pdf.add_page()

    # Main title block
    pdf_write_wrapped(
        pdf, title, line_height=10, font_style="B", font_size=18,
        color=(27, 48, 79)
    )
    pdf.ln(2)
    pdf.set_draw_color(230, 166, 55)
    pdf.set_line_width(0.7)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(7)

    lines = str(content or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    in_table = False

    for raw_line in lines:
        line = raw_line.strip()

        if not line:
            pdf.ln(2.2)
            continue

        # Markdown horizontal rules
        if re.fullmatch(r"[-*_]{3,}", line):
            pdf.ln(2)
            pdf.set_draw_color(220, 225, 232)
            pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
            pdf.ln(4)
            continue

        # Markdown headings
        heading_match = re.match(r"^(#{1,6})\s*(.*)$", line)
        if heading_match:
            level = len(heading_match.group(1))
            heading = heading_match.group(2).strip()
            pdf.ln(3 if level <= 2 else 1.5)
            size = 14 if level == 1 else 12 if level == 2 else 10.5
            pdf_write_wrapped(
                pdf, heading, line_height=size * 0.52,
                font_style="B", font_size=size,
                color=(31, 58, 94)
            )
            pdf.ln(1.5)
            continue

        # Markdown table rows: render as readable labelled lines rather than
        # allowing pipe-delimited source text to run beyond the page width.
        if line.startswith("|") and line.endswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-{3,}:?", cell or "-") for cell in cells):
                continue
            table_text = "   |   ".join(cell for cell in cells if cell)
            pdf_write_wrapped(
                pdf, table_text, line_height=6,
                font_style="", font_size=9.5,
                color=(45, 55, 70), indent=2
            )
            continue

        # Blockquotes
        if line.startswith(">"):
            quote = line.lstrip("> ").strip()
            pdf_write_wrapped(
                pdf, quote, line_height=6.2,
                font_style="I", font_size=9.5,
                color=(75, 85, 100), indent=5
            )
            continue

        # Lists
        bullet_match = re.match(r"^(?:[-*+]\s+)(.*)$", line)
        number_match = re.match(r"^(\d+)[.)]\s+(.*)$", line)
        if bullet_match:
            body = bullet_match.group(1)
            prefix = "- "
            indent = 4
        elif number_match:
            prefix = number_match.group(1) + ". "
            body = number_match.group(2)
            indent = 4
        else:
            prefix = ""
            body = line
            indent = 0

        # Remove Markdown emphasis/code delimiters while preserving the words.
        body = re.sub(r"\*\*(.*?)\*\*", r"\1", body)
        body = re.sub(r"__(.*?)__", r"\1", body)
        body = re.sub(r"(?<!\*)\*(?!\*)(.*?)(?<!\*)\*(?!\*)", r"\1", body)
        body = re.sub(r"`([^`]*)`", r"\1", body)
        body = re.sub(r"~~(.*?)~~", r"\1", body)

        pdf_write_wrapped(
            pdf, prefix + body, line_height=6.2,
            font_style="", font_size=10,
            color=(38, 42, 48), indent=indent
        )

    return bytes(pdf.output())

# --------------------------------------------------
# 8. LOGIN AND REGISTRATION
# --------------------------------------------------


# --------------------------------------------------
# LOGIN PAGE - GUEST / CREATE ACCOUNT / SIGN IN
# --------------------------------------------------

if not st.session_state.user_id and not st.session_state.is_guest:

    st.markdown(
        """
        <div style="text-align:center; padding:25px 0;">
            <h1>⚔️ SHONEN STUDY ARC</h1>
            <p style="letter-spacing:3px;">
                FOCUS • DISCIPLINE • EXCELLENCE
            </p>
            <h2>BEGIN YOUR JOURNEY</h2>
            <p>Choose how you want to continue.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("## 👤")
            st.subheader("Guest Account")
            st.write("Explore the app without registration.")

            if st.button("Continue as Guest",
                         key="guest_button",
                         use_container_width=True):

                st.session_state.is_guest = True
                st.session_state.page = "Home"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.markdown("## ✨")
            st.subheader("Create Account")
            st.write("Register as a new student.")

            if st.button("Create Account",
                         key="create_button",
                         use_container_width=True):

                st.session_state.auth_choice = "register"
                st.rerun()

    with col3:
        with st.container(border=True):
            st.markdown("## 🔐")
            st.subheader("Sign In")
            st.write("Access your existing account.")

            if st.button("Sign In / Log In",
                         key="signin_button",
                         use_container_width=True):

                st.session_state.auth_choice = "login"
                st.rerun()

    # --------------------------------------------------
    # SIGN IN FORM
    # --------------------------------------------------

    if st.session_state.auth_choice == "login":

        st.divider()
        st.subheader("Welcome Back")

        with st.form("login_form"):

            email = st.text_input("Email address")

            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_button:

            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email.strip(),
                    "password": password
                })

                if save_session(response):
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("No active login session was returned.")

            except Exception as e:
                st.error("Login failed.")
                st.code(str(e))

    # --------------------------------------------------
    # REGISTRATION FORM
    # --------------------------------------------------

    elif st.session_state.auth_choice == "register":

        st.divider()
        st.subheader("Create Your Student Account")

        with st.form("registration_form"):

            name = st.text_input("Your full name")

            class_level = st.selectbox(
                "Your class",
                [f"Class {i}" for i in range(6, 13)]
            )

            exam = st.selectbox(
                "Your target",
                ["School", "IIT JEE", "NEET", "Other"]
            )

            email = st.text_input("Email address")

            password = st.text_input(
                "Create password (minimum 8 characters)",
                type="password"
            )

            register_button = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if register_button:

            if not name.strip() or not email.strip():
                st.warning("Please enter your name and email.")

            elif len(password) < 8:
                st.warning("Password must contain at least 8 characters.")

            else:

                try:
                    response = supabase.auth.sign_up({
                        "email": email.strip(),
                        "password": password,
                        "options": {
                            "data": {
                                "display_name": name.strip(),
                                "class_level": class_level,
                                "exam": exam
                            }
                        }
                    })

                    if save_session(response):
                        st.success("Account created successfully!")
                        st.rerun()

                    else:
                        st.success(
                            "Registration successful! Please check your "
                            "email and confirm your account. Then log in."
                        )

                except Exception as e:
                    st.error("Registration failed.")
                    st.code(str(e))

    # --------------------------------------------------
    # BACK TO OPTIONS
    # --------------------------------------------------

    if st.session_state.auth_choice is not None:

        if st.button("← Back to Options"):
            st.session_state.auth_choice = None
            st.rerun()

    st.stop()

# --------------------------------------------------
# 9. LOAD STUDENT PROFILE
# --------------------------------------------------


# --------------------------------------------------
# PROFILE AUTHENTICATION DIAGNOSTIC
# --------------------------------------------------


# --------------------------------------------------
# LOAD STUDENT PROFILE
# --------------------------------------------------


# --------------------------------------------------
# STUDENT PROFILE HELPER
# --------------------------------------------------

def get_or_create_profile(user_id):
    """Load the student's profile, creating a basic one if it is missing."""
    result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )

    if result.data:
        return result.data[0]

    display_name = "Student"
    class_level = "Not set"
    exam = "Not set"

    # Try to use the metadata supplied during registration.
    try:
        auth_result = supabase.auth.get_user()
        auth_user = getattr(auth_result, "user", None)
        metadata = getattr(auth_user, "user_metadata", None) or {}
        display_name = metadata.get("display_name") or display_name
        class_level = metadata.get("class_level") or class_level
        exam = metadata.get("exam") or exam
    except Exception:
        pass

    new_profile = {
        "id": user_id,
        "student_id": "SAR-" + secrets.token_hex(5).upper(),
        "display_name": display_name,
        "class_level": class_level,
        "exam": exam
    }

    supabase.table("profiles").insert(new_profile).execute()

    result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )

    if not result.data:
        raise Exception("Profile could not be created or retrieved.")

    return result.data[0]


# --------------------------------------------------
# LOAD STUDENT PROFILE
# --------------------------------------------------

profile = None

if st.session_state.user_id and not st.session_state.is_guest:
    try:
        profile = get_or_create_profile(
            st.session_state.user_id
        )
    except Exception as e:
        st.error("Could not load your student profile.")
        st.code(str(e))
        st.stop()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("⚔️ STUDY ARC")

    if st.session_state.user_id or st.session_state.is_guest:

        st.divider()

        if st.session_state.is_guest:
            st.write("Welcome, Guest! Start your journey.")
            st.caption("Account type: Guest")

        else:
            st.caption(f"Logged in: {st.session_state.user_email}")
            st.write(
                f"Welcome back, {profile.get('display_name', 'Student')}!"
            )

            st.caption("YOUR STUDENT ID")
            st.code(profile.get("student_id", "Not generated"))

        navigation = [
            "Home",
            "My Profile",
            "Timetable Studio",
            "Focus Domain",
            "Study Academy",
            "JEE / NEET Zone",
            "Physical Training",
            "Sensei Corner",
            "Progress & XP"
        ]

        st.divider()

        for item in navigation:
            if st.button(item, use_container_width=True):
                st.session_state.page = item
                st.rerun()

        st.divider()

        if st.button("🚪 Logout", use_container_width=True):
            logout()

    st.caption("Created by Preetam Pawar")


# --------------------------------------------------
# 11. HOME DASHBOARD
# --------------------------------------------------

if st.session_state.page == "Home":

    st.title("Your Training Ground")

    if st.session_state.is_guest:
        st.write("Welcome, Guest! Start your journey.")
    else:
        st.write(
            f"Welcome back, {profile.get('display_name', 'Student')}!"
        )

    st.markdown("### Choose Your Mission")

    tiles = [
        ("📅", "Timetable Studio"),
        ("🎯", "Focus Domain"),
        ("📚", "Study Academy"),
        ("🧠", "JEE / NEET Zone"),
        ("💪", "Physical Training"),
        ("⚔️", "Sensei Corner"),
        ("🏆", "Progress & XP"),
        ("👤", "My Profile")
    ]

    for start in range(0, len(tiles), 2):
        columns = st.columns(2)

        for column, tile in zip(
            columns, tiles[start:start + 2]
        ):
            emoji, label = tile

            with column:
                st.markdown(
                    f"""
                    <div class="arc-card">
                        <h2>{emoji}</h2>
                        <h3>{label}</h3>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if st.button(
                    f"Open {label}",
                    key=f"home_{label}",
                    use_container_width=True
                ):
                    st.session_state.page = label
                    st.rerun()


# --------------------------------------------------
# 12. MY PROFILE
# --------------------------------------------------

elif st.session_state.page == "My Profile":

    st.title("My Student Profile")

    if st.session_state.is_guest:

        st.info("You are currently using Guest Mode.")

        st.write("**Account type:** Guest")
        st.write("**Student ID:** Not available")
        st.write("**Email:** Not registered")

        st.warning(
            "Create an account to get your personal Student ID."
        )

    else:

        st.markdown(
            f"<div class='student-id'>{profile['student_id']}</div>",
            unsafe_allow_html=True
        )

        st.write("")

        st.write("**Name:**", profile.get("display_name"))
        st.write("**Class:**", profile.get("class_level"))
        st.write("**Exam target:**", profile.get("exam"))
        st.write("**Email:**", st.session_state.user_email)

        st.info(
            "Your Student ID is unique. Use your registered email "
            "and password to sign in on another device."
        )


# --------------------------------------------------
# 13. TIMETABLE STUDIO
# --------------------------------------------------


# --------------------------------------------------
# 13. TIMETABLE STUDIO
# --------------------------------------------------

elif st.session_state.page == "Timetable Studio":

    st.title("📅 Timetable Studio")
    st.write("Build your daily routine automatically.")

    # Initialize timetable storage
    if "timetable_rows" not in st.session_state:
        st.session_state.timetable_rows = []

    if "timetable_version" not in st.session_state:
        st.session_state.timetable_version = 0

    st.subheader("1. Tell us about your routine")

    study_date = st.date_input(
        "Timetable date",
        value=date.today()
    )

    col1, col2 = st.columns(2)

    with col1:
        wake_time = st.time_input(
            "When do you wake up?",
            value=dt_time(5, 30)
        )

        school_start = st.time_input(
            "School starts at",
            value=dt_time(8, 0)
        )

        school_end = st.time_input(
            "School ends at",
            value=dt_time(14, 30)
        )

    with col2:
        sleep_time = st.time_input(
            "When do you sleep?",
            value=dt_time(22, 0)
        )

        study_hours = st.number_input(
            "Daily self-study hours",
            min_value=1,
            max_value=8,
            value=3
        )

        homework_hours = st.number_input(
            "Homework hours",
            min_value=0,
            max_value=4,
            value=1
        )

    st.divider()

    st.subheader("2. Customize your routine")

    training = st.checkbox(
        "Include physical training",
        value=True
    )

    training_minutes = 45

    if training:
        training_minutes = st.select_slider(
            "Training duration",
            options=[30, 45, 60],
            value=45,
            format_func=lambda x: f"{x} minutes"
        )

    extra_revision = st.checkbox(
        "Include an extra revision session",
        value=True
    )

    morning_revision = st.checkbox(
        "Include morning revision",
        value=False
    )

    st.divider()

    # --------------------------------------------------
    # GENERATE TIMETABLE
    # --------------------------------------------------

    if st.button(
        "⚡ Generate My Timetable",
        use_container_width=True
    ):

        def minutes(value):
            return value.hour * 60 + value.minute

        def show_time(value):
            value = value % 1440
            hour = value // 60
            minute = value % 60

            suffix = "AM" if hour < 12 else "PM"
            display_hour = hour % 12

            if display_hour == 0:
                display_hour = 12

            return f"{display_hour}:{minute:02d} {suffix}"

        wake = minutes(wake_time)
        sleep = minutes(sleep_time)
        school_start_min = minutes(school_start)
        school_end_min = minutes(school_end)

        if sleep <= wake:
            sleep += 1440

        if school_end_min <= school_start_min:
            school_end_min += 1440

        if not (
            wake < school_start_min < school_end_min < sleep
        ):
            st.error(
                "Please check your timings. The order should be "
                "wake-up, school start, school end, and sleep."
            )

        else:

            rows = []
            cursor = wake

            def add_task(name, duration):
                global_cursor = cursor

                rows.append({
                    "Start": show_time(global_cursor),
                    "End": show_time(global_cursor + duration),
                    "Activity": name
                })

                return global_cursor + duration

            # Morning routine: never schedule an activity over school time.
            morning_tasks = [
                ("Wake up and freshen up", 30),
                ("Breakfast and preparation", 30)
            ]

            for task_name, planned_minutes in morning_tasks:
                available = school_start_min - cursor
                if available <= 0:
                    break

                actual_minutes = min(planned_minutes, available)
                cursor = add_task(task_name, actual_minutes)

            if morning_revision:
                if cursor + 30 <= school_start_min:
                    cursor = add_task("Morning revision", 30)
                else:
                    st.warning(
                        "There wasn't enough free time before school "
                        "for the full morning revision session."
                    )

            if cursor < school_start_min:
                rows.append({
                    "Start": show_time(cursor),
                    "End": show_time(school_start_min),
                    "Activity": "Personal time / get ready for school"
                })
                cursor = school_start_min

            # School
            rows.append({
                "Start": show_time(school_start_min),
                "End": show_time(school_end_min),
                "Activity": "School / Classes"
            })

            cursor = school_end_min

            # After-school routine
            cursor = add_task("Rest and lunch", 45)
            cursor = add_task("Freshen up and prepare", 15)

            if training:
                cursor = add_task(
                    "Physical Training",
                    training_minutes
                )

            if homework_hours > 0:
                cursor = add_task(
                    "Homework",
                    int(homework_hours * 60)
                )

            # Divide study into focused sessions
            remaining = int(study_hours * 60)
            session_number = 1

            while remaining > 0:

                session_length = min(50, remaining)

                cursor = add_task(
                    f"Focused Study Session {session_number}",
                    session_length
                )

                remaining -= session_length
                session_number += 1

                if remaining > 0:
                    cursor = add_task("Short Break", 10)

            cursor = add_task("Dinner and family time", 45)

            if extra_revision:
                cursor = add_task("Extra Revision", 30)

            cursor = add_task("Prepare for tomorrow", 15)

            st.session_state.timetable_rows = rows
            st.session_state.timetable_version += 1

            if cursor > sleep:
                st.warning(
                    "Your generated routine goes beyond your sleep time. "
                    "Reduce study, homework or training hours, or edit "
                    "the timetable below."
                )
            else:
                st.success("Your timetable has been generated!")

    # --------------------------------------------------
    # EDIT GENERATED TIMETABLE
    # --------------------------------------------------

    if st.session_state.timetable_rows:

        st.divider()
        st.subheader("3. Edit Your Timetable")

        st.caption(
            "Change activity names and timings directly in the table. "
            "You can also add or delete rows."
        )

        edited_timetable = st.data_editor(
            st.session_state.timetable_rows,
            num_rows="dynamic",
            use_container_width=True,
            key=f"timetable_editor_{st.session_state.timetable_version}"
        )

        edited_rows = edited_timetable.to_dict(
            orient="records"
        )

        # --------------------------------------------------
        # SAVE TIMETABLE
        # --------------------------------------------------

        if st.button(
            "💾 Save Timetable",
            use_container_width=True
        ):

            schedule_data = {
                "date": str(study_date),
                "content": edited_rows
            }

            if st.session_state.is_guest:
                st.session_state.timetable_rows = edited_rows
                st.info(
                    "Guest timetable is available in this session. "
                    "Create an account to save it to your account."
                )

            else:
                try:
                    supabase.table("timetables").insert({
                        "user_id": st.session_state.user_id,
                        "schedule": schedule_data
                    }).execute()

                    st.session_state.timetable_rows = edited_rows
                    st.success("Your timetable has been saved!")

                except Exception as e:
                    st.error("Could not save timetable.")
                    st.code(str(e))

        # --------------------------------------------------
        # DOWNLOAD PDF
        # --------------------------------------------------

        st.divider()
        st.subheader("4. Download Your Timetable")

        pdf_text = f"Date: {study_date}\n\n"

        for row in edited_rows:
            pdf_text += (
                f"{row.get('Start', '')} - "
                f"{row.get('End', '')} | "
                f"{row.get('Activity', '')}\n"
            )

        pdf_data = create_pdf(
            "My Daily Study Timetable",
            pdf_text
        )

        st.download_button(
            "📄 Download Timetable PDF",
            data=pdf_data,
            file_name="Shonen_Study_Timetable.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    else:
        st.info(
            "Answer the questions above and click "
            "'Generate My Timetable' to get started."
        )

# --------------------------------------------------
# 14. FOCUS DOMAIN
# --------------------------------------------------

elif st.session_state.page == "Focus Domain":

    st.title("🎯 Focus Domain")

    st.write("Complete a focused study session.")

    focus_minutes = st.number_input(
        "How many minutes will you study?",
        min_value=5,
        max_value=180,
        value=25,
        step=5
    )

    focus_task = st.text_input(
        "Your mission",
        placeholder="Example: Complete 20 mathematics questions"
    )

    st.info(
        "The full-screen study mode and Chrome website blocker "
        "will be added in a later development phase."
    )

    if st.button("Complete Study Session"):

        if st.session_state.is_guest:
            st.info(
                "Guest mode: this session is not saved to an account. "
                "Create an account to keep your study progress."
            )
        else:
            try:
                supabase.table("study_progress").insert({
                    "user_id": st.session_state.user_id,
                    "focus_minutes": int(focus_minutes),
                    "tasks_completed": 1 if focus_task.strip() else 0
                }).execute()

                st.success("Study session recorded! Keep going.")

            except Exception as e:
                st.error("Could not save your session.")
                st.code(str(e))

# --------------------------------------------------

# --------------------------------------------------

# --------------------------------------------------
# 15. STUDY ACADEMY
# --------------------------------------------------

elif st.session_state.page == "Study Academy":

    st.title("📚 Study Academy")
    st.caption("Your personal NCERT learning centre.")

    col1, col2 = st.columns(2)

    with col1:
        student_class = st.selectbox(
            "Select your class",
            [6, 7, 8, 9, 10, 11, 12],
            index=3
        )

    with col2:
        academic_session = st.selectbox(
            "Academic session",
            ["2026-27", "2025-26"]
        )

    subject_options = [
        "Mathematics",
        "Science",
        "English",
        "Social Science"
    ]

    if student_class in [11, 12]:
        subject_options = [
            "Physics",
            "Chemistry",
            "Mathematics",
            "Biology",
            "English",
            "Computer Science"
        ]

    subject = st.selectbox(
        "Choose your subject",
        subject_options
    )

    st.divider()
    st.subheader("📖 Chapter Learning")

    chapter = st.text_input(
        "Enter chapter or topic name",
        placeholder="Example: Motion, Trigonometry..."
    )

    st.divider()
    st.subheader("📑 Official Syllabus")

    st.markdown(
        "[Open CBSE Official Curriculum](https://cbseacademic.nic.in/)"
    )

    st.markdown(
        "[Open NCERT Official Syllabus](https://ncert.nic.in/)"
    )

    if student_class == 9 and academic_session == "2026-27":
        st.info(
            "Check the revised 2026-27 curriculum "
            "for your selected class."
        )

    st.divider()
    st.subheader("🤖 Sensei AI - Complete Chapter Notes")

    if st.button(
        "✨ Generate Complete Chapter Notes",
        use_container_width=True
    ):

        if not chapter.strip():
            st.warning("Please enter a chapter name.")

        else:

            prompt = f"""
You are an expert CBSE and NCERT teacher.

Prepare COMPLETE, DETAILED NOTES for the ENTIRE chapter.

Class: {student_class}
Academic Session: {academic_session}
Subject: {subject}
Chapter: {chapter}

IMPORTANT INSTRUCTIONS:

1. Cover the entire chapter, not just one topic.
2. Include all major headings and subheadings.
3. Explain every important concept in detail.
4. Include definitions, keywords and important facts.
5. Include examples and applications.
6. Include formulas and explain their symbols.
7. Include tables, comparisons and classifications.
8. Include textbook information boxes when verifiable.
9. Include important exam questions with answers.
10. End with a chapter summary and quick revision sheet.
11. Use simple, student-friendly language.
12. Do not skip important topics.
13. Do not invent textbook content.
14. Clearly mention if syllabus information cannot be verified.
15. Write for a Class {student_class} student using very simple, natural English.
16. Explain difficult words immediately in easy words.
17. Keep sentences short. Teach step by step as a friendly school teacher.
18. Do NOT use LaTeX, Markdown math, dollar signs, or code-style formulas.
19. Write equations in plain text, for example: 2x + 3y = 7.
20. Write fractions as 5/3 and powers as x squared or x cubed.
21. Never leave symbols such as $, \\, \\frac, \\implies, or \\mathbb in the notes.
22. Explain what every letter in a formula means in simple words.

Generate comprehensive notes for the WHOLE chapter.
Do not ask the student what they want to learn.
"""

            with st.spinner(
                "Sensei is preparing your complete chapter notes..."
            ):
                result = ask_gemini(prompt)

            st.session_state.study_result = result
            st.session_state.study_chapter = chapter

    if st.session_state.get("study_result"):

        st.divider()
        st.subheader("📖 Complete Chapter Notes")

        st.markdown(st.session_state.study_result)

        if st.button("📄 Prepare PDF from These Notes"):

            pdf_data = create_pdf(
                f"{st.session_state.study_chapter} - Complete Notes",
                st.session_state.study_result
            )

            st.download_button(
                "⬇️ Download Complete Chapter PDF",
                data=pdf_data,
                file_name="Complete_Chapter_Notes.pdf",
                mime="application/pdf"
            )

# --------------------------------------------------
# END STUDY ACADEMY
# --------------------------------------------------
# --------------------------------------------------

# --------------------------------------------------

# --------------------------------------------------

# --------------------------------------------------
# JEE / NEET ARENA
# --------------------------------------------------

elif st.session_state.page == "JEE / NEET Zone":

    st.title("🧠 JEE / NEET Arena")
    st.write("Your competitive examination preparation centre.")

    exam_type = st.selectbox(
        "Choose examination",
        ["IIT JEE", "NEET"],
        key="jee_exam_type"
    )

    student_class = st.selectbox(
        "Choose class",
        ["Class 11", "Class 12", "Dropper"],
        key="jee_student_class"
    )

    subjects = (
        ["Physics", "Chemistry", "Mathematics"]
        if exam_type == "IIT JEE"
        else ["Physics", "Chemistry", "Biology"]
    )

    subject = st.selectbox(
        "Choose subject",
        subjects,
        key="jee_subject"
    )

    jee_chapter = st.text_input(
        "Enter chapter or topic name",
        key="jee_chapter_input"
    )

    if st.button("Generate Complete Notes", use_container_width=True):

        if not jee_chapter.strip():
            st.warning("Please enter a chapter name.")

        else:
            prompt = f"""
You are an expert competitive examination teacher.

Prepare detailed chapter-wise notes.

Examination: {exam_type}
Class: {student_class}
Subject: {subject}
Chapter: {jee_chapter}

Include:
1. Important concepts.
2. Detailed explanations.
3. Important formulas and derivations.
4. Solved examples.
5. Exam strategies.
6. Common mistakes.
7. Previous-year-style questions (not falsely labelled as actual PYQs).
8. Practice MCQs with answers.
9. Quick revision sheet.

Use clear headings and student-friendly language.
"""

            with st.spinner("Preparing your notes..."):
                result = ask_gemini(prompt)

            st.session_state["jee_notes"] = result
            st.session_state["jee_chapter_name"] = jee_chapter

    if st.session_state.get("jee_notes"):
        st.divider()
        st.subheader(
            st.session_state.get("jee_chapter_name", "Chapter Notes")
        )
        st.markdown(st.session_state["jee_notes"])

# --------------------------------------------------
# END JEE / NEET ARENA
# --------------------------------------------------
# --------------------------------------------------

# --------------------------------------------------
# 17. PHYSICAL TRAINING
# --------------------------------------------------

elif st.session_state.page == "Physical Training":

    st.title("💪 Physical Training Arc")

    workout = st.selectbox(
        "Choose your training",
        [
            "Home Calisthenics",
            "Strength Training",
            "Yoga and Posture",
            "Cardio and Stamina"
        ]
    )

    duration = st.selectbox(
        "Workout duration",
        [20, 30, 45, 60]
    )

    st.write("**Training:**", workout)
    st.write("**Duration:**", f"{duration} minutes")

    st.info(
        "Personalised workout plans and training progress "
        "will be added in the next phase."
    )

# --------------------------------------------------
# 18. SENSEI CORNER
# --------------------------------------------------

elif st.session_state.page == "Sensei Corner":

    st.title("⚔️ Sensei Corner")

    reflection = st.text_area(
        "What did you achieve today?",
        height=150
    )

    if st.button("Save Reflection"):

        if reflection.strip():
            st.success("Reflection written! Keep improving.")
        else:
            st.warning("Write something before saving.")

    st.info(
        "AI Sensei mentoring and daily mindset missions "
        "will be added in the next phase."
    )

# --------------------------------------------------
# 19. PROGRESS AND XP
# --------------------------------------------------

elif st.session_state.page == "Progress & XP":

    st.title("🏆 Progress & XP")

    if st.session_state.is_guest:
        st.info(
            "Progress tracking is available after you create a student account. "
            "Guest sessions are not linked to a permanent profile."
        )
    else:
        try:
            result = (
                supabase.table("study_progress")
                .select("*")
                .eq("user_id", st.session_state.user_id)
                .execute()
            )

            records = result.data or []

            total_minutes = sum(
                row.get("focus_minutes", 0) for row in records
            )

            total_tasks = sum(
                row.get("tasks_completed", 0) for row in records
            )

            col1, col2 = st.columns(2)

            col1.metric("Focus Minutes", total_minutes)
            col2.metric("Tasks Completed", total_tasks)

            st.metric("Total XP", total_minutes + total_tasks * 10)

        except Exception as e:
            st.error("Could not load progress.")
            st.code(str(e))

# --------------------------------------------------
# 20. FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    "<p style='text-align:center;color:#A1A1AA;'>"
    "SHONEN STUDY ARC • FOCUS • DISCIPLINE • EXCELLENCE"
    "</p>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;color:#A1A1AA;'>"
    "Created by Preetam Pawar"
    "</p>",
    unsafe_allow_html=True
)
