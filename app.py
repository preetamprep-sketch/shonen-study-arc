
# ============================================================
# SHONEN STUDY ARC
# Created by Preetam Pawar
# Complete Streamlit Application
# ============================================================

import streamlit as st
import streamlit.components.v1 as components
import time
import re
from datetime import datetime

# Optional integrations
try:
    from google import genai
except ImportError:
    genai = None

try:
    from fpdf import FPDF
except ImportError:
    FPDF = None

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Shonen Study Arc",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CINEMATIC STARTUP SCREEN
# ============================================================

if "splash_shown" not in st.session_state:
    st.session_state.splash_shown = False

if not st.session_state.splash_shown:

    splash = st.empty()

    with splash:
        st.markdown("""
        <style>
        .splash-screen {
            position: fixed;
            inset: 0;
            z-index: 999999;
            background:
                radial-gradient(circle at 50% 40%,
                #18234b 0%, #090d1c 48%, #03050c 100%);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            font-family: Arial, sans-serif;
            animation: fadeIn 1.2s ease;
        }

        .splash-logo {
            font-size: clamp(35px, 7vw, 65px);
            font-weight: 900;
            letter-spacing: 5px;
            line-height: 1.15;
            color: white;
            text-shadow:
                0 0 10px #5c8dff,
                0 0 25px #4169e1,
                0 0 55px #4169e1;
            animation: glow 2s infinite alternate;
        }

        .splash-subtitle {
            color: #a8b9e8;
            font-size: 13px;
            letter-spacing: 3px;
            margin-top: 22px;
        }

        .splash-line {
            width: 130px;
            height: 3px;
            background: linear-gradient(
                90deg, transparent, #65a4ff, transparent
            );
            margin: 30px auto;
        }

        .creator {
            color: #dce6ff;
            font-size: 15px;
            letter-spacing: 2px;
            line-height: 2;
        }

        .creator span {
            color: #78aaff;
            font-weight: bold;
            font-size: 19px;
        }

        .loading-text {
            color: #8194c5;
            font-size: 11px;
            letter-spacing: 3px;
            margin-top: 55px;
            animation: pulse 1.5s infinite;
        }

        .loading-bar {
            width: 180px;
            height: 3px;
            background: #202b4b;
            margin-top: 15px;
            overflow: hidden;
            border-radius: 10px;
        }

        .loading-fill {
            height: 100%;
            width: 100%;
            background: #65a4ff;
            transform-origin: left;
            animation: loading 6s linear forwards;
        }

        @keyframes glow {
            from {
                text-shadow: 0 0 10px #4169e1;
            }
            to {
                text-shadow:
                    0 0 20px #65a4ff,
                    0 0 45px #4169e1,
                    0 0 70px #4169e1;
            }
        }

        @keyframes pulse {
            50% { opacity: 0.35; }
        }

        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        @keyframes loading {
            from { transform: scaleX(0); }
            to { transform: scaleX(1); }
        }
        </style>

        <div class="splash-screen">
            <div class="splash-logo">
                SHONEN<br>STUDY ARC
            </div>

            <div class="splash-subtitle">
                YOUR JOURNEY. YOUR DISCIPLINE. YOUR VICTORY.
            </div>

            <div class="splash-line"></div>

            <div class="creator">
                CREATED BY<br>
                <span>PREETAM PAWAR</span>
            </div>

            <div class="loading-text">
                INITIALIZING YOUR ACADEMY...
            </div>

            <div class="loading-bar">
                <div class="loading-fill"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    time.sleep(6)

    splash.empty()
    st.session_state.splash_shown = True

# ============================================================
# CUSTOM DESIGN
# ============================================================

st.markdown("""
<style>
.stApp {
    background: #080d19;
    color: #edf2ff;
}

[data-testid="stSidebar"] {
    background: #0d1425;
    border-right: 1px solid #202c47;
}

h1, h2, h3 {
    color: #f0f5ff;
}

p, label, .stMarkdown {
    color: #d2dcf2;
}

div.stButton > button {
    background: linear-gradient(135deg, #4169e1, #7048d8);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 700;
    transition: 0.2s;
}

div.stButton > button:hover {
    border: 1px solid #9bbaff;
    transform: translateY(-2px);
    color: white;
}

.panel {
    background: linear-gradient(135deg, #141f36, #10182b);
    border: 1px solid #293858;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 15px;
}

.tag {
    color: #85aaff;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
}

.muted {
    color: #9eafd0;
}

.hero {
    background: linear-gradient(120deg, #17284c, #29204c);
    padding: 30px;
    border-radius: 20px;
    border: 1px solid #344c7d;
    margin-bottom: 20px;
}

.metric-card {
    background: #131e33;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #283956;
}

hr {
    border-color: #263550;
}

.stProgress > div > div > div {
    background: #648fff;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default

def ai(prompt, fallback="AI is not configured yet."):
    api_key = secret("GEMINI_API_KEY")

    if not genai:
        return "Gemini package is not installed. Add google-genai to requirements.txt."

    if not api_key:
        return fallback

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text or fallback

    except Exception as e:
        return f"AI request failed: {str(e)}"

def header(tag, title, subtitle):
    st.markdown(
        f"""
        <div style="margin-bottom:25px;">
            <div class="tag">{tag}</div>
            <h1 style="margin-top:8px;">{title}</h1>
            <p class="muted">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

def slug(text):
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text)
    return text.strip("-").lower() or "study-material"

def downloads(filename, content):
    st.download_button(
        "⬇️ Download as TXT",
        data=content,
        file_name=slug(filename) + ".txt",
        mime="text/plain"
    )

    if FPDF:
        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.set_font("Arial", size=11)

            for line in content.encode(
                "latin-1", "replace"
            ).decode("latin-1").split("\n"):
                pdf.multi_cell(0, 7, line)

            pdf_data = bytes(pdf.output())

            st.download_button(
                "📄 Download as PDF",
                data=pdf_data,
                file_name=slug(filename) + ".pdf",
                mime="application/pdf"
            )
        except Exception:
            st.caption("PDF export unavailable for this content.")

# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "profile": {
        "name": "",
        "age": 16,
        "class": "Class 9",
        "exam": "School"
    },
    "tasks": [],
    "notes": [],
    "journal": [],
    "focus_minutes": 0,
    "focus_sessions": 0,
    "pro": False,
    "journal_entry": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown("""
    <div style="text-align:center; padding:12px 0;">
        <div style="font-size:35px;">⚡</div>
        <h2 style="color:#8eb1ff;">SHONEN STUDY ARC</h2>
        <p class="muted">Level up your potential.</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    pages = [
        "Home",
        "My Profile",
        "Mission Planner",
        "Focus Arena",
        "NCERT Study Lab",
        "JEE / NEET Zone",
        "Physical Training",
        "Sensei Corner",
        "Progress & Rewards",
        "Settings"
    ]

    page = st.radio(
        "YOUR ACADEMY",
        pages,
        label_visibility="visible"
    )

    st.divider()

    st.caption("CREATED BY")
    st.markdown("**Preetam Pawar**")

    st.caption("Learn with focus. Grow with discipline.")

# ============================================================
# HOME
# ============================================================

if page == "Home":

    header(
        "WELCOME TO YOUR ACADEMY",
        "Your next level starts today.",
        "Study smarter. Stay consistent. Become stronger."
    )

    student = st.session_state.profile["name"] or "Student"

    st.markdown(
        f"""
        <div class="hero">
            <div class="tag">YOUR PERSONAL ACADEMY</div>
            <h1>Welcome back, {student} ⚡</h1>
            <p>Your journey is built one mission at a time.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    done = sum(
        task["done"] for task in st.session_state.tasks
    )

    a, b, c = st.columns(3)

    a.metric("Missions completed", done)
    b.metric("Focus sessions", st.session_state.focus_sessions)
    c.metric("Focus minutes", st.session_state.focus_minutes)

    st.subheader("Your academy")

    cards = [
        ("📚", "NCERT Study Lab", "Notes, explanations and revision."),
        ("🎯", "JEE / NEET Zone", "Competitive exam preparation."),
        ("⏱️", "Focus Arena", "Build concentration."),
        ("🏋️", "Physical Training", "Movement and fitness."),
        ("🧠", "Sensei Corner", "Mindset and reflection."),
        ("🏆", "Progress & Rewards", "Track your achievements.")
    ]

    for row in range(0, len(cards), 3):
        cols = st.columns(3)

        for col, card in zip(cols, cards[row:row + 3]):
            with col:
                st.markdown(
                    f"""
                    <div class="panel">
                        <h2>{card[0]}</h2>
                        <h3>{card[1]}</h3>
                        <p class="muted">{card[2]}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    st.subheader("Today's motivation")

    st.markdown("""
    <div class="panel">
        <h3>🔥 Discipline beats temporary motivation.</h3>
        <p class="muted">
        You don't need to be perfect. You need to keep showing up.
        </p>
    </div>
    """, unsafe_allow_html=True)

# ============================================================
# MY PROFILE
# ============================================================

elif page == "My Profile":

    header(
        "YOUR IDENTITY",
        "My profile",
        "Set up your personal study identity."
    )

    profile = st.session_state.profile

    with st.form("profile_form"):

        name = st.text_input(
            "Your name",
            value=profile["name"]
        )

        age = st.number_input(
            "Age",
            min_value=10,
            max_value=30,
            value=profile["age"]
        )

        student_class = st.selectbox(
            "Your class",
            [
                "Class 6", "Class 7", "Class 8",
                "Class 9", "Class 10", "Class 11",
                "Class 12", "Dropper", "Other"
            ],
            index=[
                "Class 6", "Class 7", "Class 8",
                "Class 9", "Class 10", "Class 11",
                "Class 12", "Dropper", "Other"
            ].index(profile["class"])
        )

        exam = st.selectbox(
            "Your preparation goal",
            ["School", "IIT JEE", "NEET", "Other"]
        )

        submitted = st.form_submit_button("Save profile")

        if submitted:
            st.session_state.profile = {
                "name": name,
                "age": age,
                "class": student_class,
                "exam": exam
            }

            st.success("Profile saved successfully!")

# ============================================================
# MISSION PLANNER
# ============================================================

elif page == "Mission Planner":

    header(
        "PLAN • EXECUTE • COMPLETE",
        "Mission planner",
        "Turn your goals into manageable daily missions."
    )

    with st.form("mission_form"):

        task_name = st.text_input(
            "Mission name",
            placeholder="Example: Complete Physics chapter"
        )

        priority = st.selectbox(
            "Priority",
            ["High", "Medium", "Low"]
        )

        submitted = st.form_submit_button("Add mission")

        if submitted:
            if task_name.strip():
                st.session_state.tasks.append({
                    "name": task_name.strip(),
                    "priority": priority,
                    "done": False
                })

                st.success("Mission added!")
            else:
                st.warning("Enter a mission name.")

    st.divider()

    st.subheader("Your missions")

    if not st.session_state.tasks:
        st.info("No missions yet. Add your first mission above.")

    for i, task in enumerate(st.session_state.tasks):

        col1, col2, col3 = st.columns([5, 2, 1])

        with col1:
            st.write(
                ("✅ " if task["done"] else "🎯 ")
                + task["name"]
            )

        with col2:
            st.caption(
                f"Priority: {task['priority']}"
            )

        with col3:
            if st.button("✓", key=f"task_{i}"):
                st.session_state.tasks[i]["done"] = (
                    not st.session_state.tasks[i]["done"]
                )
                st.rerun()

    total = len(st.session_state.tasks)
    completed = sum(
        task["done"] for task in st.session_state.tasks
    )

    if total:
        st.progress(completed / total)
        st.caption(f"{completed} of {total} missions completed.")

# ============================================================
# FOCUS ARENA
# ============================================================

elif page == "Focus Arena":

    header(
        "DEEP WORK • ZERO DISTRACTIONS",
        "Focus arena",
        "Give your attention to one mission at a time."
    )

    minutes = st.select_slider(
        "Choose your focus duration",
        options=[5, 10, 15, 20, 25, 30, 45, 60],
        value=25
    )

    st.markdown(
        f"""
        <div class="panel" style="text-align:center;">
            <div class="tag">YOUR FOCUS SPRINT</div>
            <h1 style="font-size:55px;">{minutes}:00</h1>
            <p class="muted">One task. One mission. Full attention.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    components.html(
        f"""
        <div style="background:#10182b;padding:18px;border-radius:14px;text-align:center;color:white;">
            <div id="timer" style="font-size:45px;font-weight:bold;color:#8eb1ff;">
                {minutes:02d}:00
            </div>
            <button id="start" style="padding:10px 22px;border:0;border-radius:8px;background:#4169e1;color:white;cursor:pointer;">
                Start
            </button>
            <button id="reset" style="padding:10px 22px;border:0;border-radius:8px;background:#293858;color:white;cursor:pointer;">
                Reset
            </button>
            <p id="status" style="color:#a8b9e8;">Ready to focus?</p>
        </div>

        <script>
        let total = {minutes} * 60;
        let remaining = total;
        let interval = null;

        const timer = document.getElementById("timer");
        const status = document.getElementById("status");
        const start = document.getElementById("start");
        const reset = document.getElementById("reset");

        function display() {{
            let m = Math.floor(remaining / 60);
            let s = remaining % 60;
            timer.textContent =
                String(m).padStart(2, "0") + ":" +
                String(s).padStart(2, "0");
        }}

        start.onclick = function() {{
            if (interval) return;

            status.textContent = "Focus mode activated!";
            interval = setInterval(function() {{
                remaining--;
                display();

                if (remaining <= 0) {{
                    clearInterval(interval);
                    interval = null;
                    status.textContent = "Sprint complete! Great work!";
                    alert("Focus sprint completed!");
                }}
            }}, 1000);
        }};

        reset.onclick = function() {{
            clearInterval(interval);
            interval = null;
            remaining = total;
            display();
            status.textContent = "Timer reset. Ready again?";
        }};
        </script>
        """,
        height=190
    )

    st.info(
        "After completing your sprint, log it below to update your progress."
    )

    if st.button("Log completed focus sprint"):
        st.session_state.focus_sessions += 1
        st.session_state.focus_minutes += minutes
        st.success("Focus sprint logged!")

# ============================================================
# NCERT STUDY LAB
# ============================================================

elif page == "NCERT Study Lab":

    header(
        "UNDERSTAND • RECALL • APPLY",
        "NCERT study lab",
        "Generate notes and revision aids."
    )

    c1, c2 = st.columns(2)

    cls = c1.selectbox(
        "Class",
        [
            "Class 6", "Class 7", "Class 8",
            "Class 9", "Class 10", "Class 11", "Class 12"
        ],
        index=3
    )

    subject = c2.selectbox(
        "Subject",
        [
            "Science", "Mathematics", "Social Science",
            "English", "Biology", "Physics", "Chemistry"
        ]
    )

    chapter = st.text_input(
        "Chapter / topic",
        placeholder="Enter the exact chapter name"
    )

    kind = st.selectbox(
        "Create",
        [
            "Detailed short notes",
            "Quick revision sheet",
            "Important questions",
            "Flashcards",
            "Simple explanation"
        ]
    )

    boxes = st.checkbox(
        "Include activities, textbook boxes and key terms",
        True
    )

    if st.button("Create study material"):

        if not chapter.strip():
            st.warning("Enter a chapter name.")

        else:
            prompt = f"""
            Act as a careful CBSE/NCERT study tutor.

            Create {kind} for {cls}, {subject}, topic {chapter}.

            Include:
            - Key definitions
            - Concepts
            - Examples
            - Formulas and dates where relevant
            - Common mistakes
            - Exam-focused points

            {'Include relevant activities, textbook boxes and key terms.' if boxes else ''}

            Use clear headings.
            Do not claim to reproduce every textbook line.
            Mark uncertain textbook alignment for checking.
            """

            with st.spinner("Sensei is preparing your study material..."):
                result = ai(
                    prompt,
                    "Gemini is not connected. Add GEMINI_API_KEY in Streamlit Secrets."
                )

            st.session_state.notes.insert(
                0,
                {
                    "title": chapter + " — " + kind,
                    "body": result
                }
            )

            st.markdown(result)
            downloads(chapter + "-" + kind, result)

    if st.session_state.notes:

        with st.expander("Recent generated materials"):

            for item in st.session_state.notes[:5]:
                st.markdown("**" + item["title"] + "**")
                st.markdown(item["body"])

# ============================================================
# JEE / NEET ZONE
# ============================================================

elif page == "JEE / NEET Zone":

    header(
        "COMPETITIVE PREPARATION",
        "JEE / NEET zone",
        "Formula revision, concept checks and original practice questions."
    )

    track = st.radio(
        "Track",
        ["IIT JEE", "NEET"],
        horizontal=True
    )

    subject = st.selectbox(
        "Subject",
        ["Physics", "Chemistry", "Mathematics"]
        if track == "IIT JEE"
        else ["Physics", "Chemistry", "Biology"]
    )

    topic = st.text_input("Topic")

    resource = st.selectbox(
        "Resource",
        [
            "Formula / fact sheet",
            "Concept explanation",
            "Original DPP (8 questions)",
            "Common mistakes and traps"
        ]
    )

    level = st.selectbox(
        "Difficulty",
        ["Foundation", "Moderate", "Advanced"]
    )

    if st.button("Generate resource"):

        if not topic.strip():
            st.warning("Enter a topic.")

        else:
            prompt = f"""
            Create a {resource} for {track},
            subject {subject}, topic {topic}, level {level}.

            Define formula symbols and SI units.
            For DPP create 8 original questions with answer key and solutions.
            Never label generated questions as official previous-year questions.
            Avoid ambiguous questions.
            """

            with st.spinner("Preparing your competitive exam resource..."):
                result = ai(
                    prompt,
                    "Add GEMINI_API_KEY in Streamlit Secrets to generate this resource."
                )

            st.markdown(result)
            downloads(topic + "-" + resource, result)

    st.divider()

    st.subheader("Accuracy ladder")

    attempted = st.number_input(
        "Questions attempted",
        0,
        300,
        20
    )

    correct = st.number_input(
        "Correct answers",
        0,
        int(attempted),
        min(15, int(attempted))
    )

    if attempted:

        score = correct / attempted

        st.metric("Accuracy", f"{score * 100:.1f}%")
        st.progress(score)

        st.caption(
            "Below 60%: revisit concepts. "
            "60–85%: analyse mistakes. "
            "Above 85%: try timed mixed practice."
        )

# ============================================================
# PHYSICAL TRAINING
# ============================================================

elif page == "Physical Training":

    header(
        "BUILD ENERGY, NOT PRESSURE",
        "Physical training",
        "General movement ideas to support energy, mobility and wellbeing."
    )

    goal = st.selectbox(
        "Movement goal",
        [
            "General fitness",
            "Mobility and posture",
            "Light cardio",
            "Strength basics",
            "Recovery / stretching"
        ]
    )

    duration = st.slider(
        "Time available",
        5, 60, 20, 5
    )

    equipment = st.selectbox(
        "Equipment",
        [
            "No equipment",
            "Resistance band",
            "Dumbbells",
            "Gym access"
        ]
    )

    effort = st.selectbox(
        "Effort",
        ["Easy", "Moderate", "Energetic"]
    )

    avoid = st.text_input(
        "Movements to avoid (optional)"
    )

    if st.button("Build movement session"):

        prompt = f"""
        Create a safe age-appropriate general movement session.

        Goal: {goal}
        Duration: {duration} minutes
        Equipment: {equipment}
        Effort: {effort}
        Avoid: {avoid or 'none supplied'}

        Include warm-up, main block, cool-down and rest.
        No maximal lifting, extreme dieting or exercising through pain.
        Tell the student to stop for pain, dizziness or unusual breathlessness.
        """

        fallback = f"""
        ### {duration}-minute movement session

        1. Warm up gently for 4 minutes.
        2. Main block for {max(3, duration - 8)} minutes:
           comfortable walking, chair squats, wall push-ups and gentle mobility.
        3. Cool down for 4 minutes.

        Keep effort comfortable. Stop if you feel pain, dizziness
        or unusual breathlessness.
        """

        with st.spinner("Building your movement session..."):
            result = ai(prompt, fallback)

        st.markdown(result)
        downloads("movement-session", result)

    st.warning(
        "General wellness information only, not medical advice. "
        "Avoid pain and ask a trusted adult or qualified professional "
        "about injuries or health concerns."
    )

    st.subheader("Study-break movement")

    st.write(
        "Stand and stretch gently · walk for a few minutes · "
        "relax your eyes · roll shoulders comfortably."
    )

# ============================================================
# SENSEI CORNER
# ============================================================

elif page == "Sensei Corner":

    header(
        "MINDSET • REFLECTION • RESET",
        "Sensei corner",
        "Pause, reflect and choose a small next step. No judgement."
    )

    st.markdown("""
    <div class="panel">
        <span class="tag">SENSEI NOTE</span>
        <h3>You do not need to win the whole day.</h3>
        <p class="muted">
        Choose the next helpful action. A difficult day is not a failed identity.
        </p>
    </div>
    """, unsafe_allow_html=True)

    mood = st.select_slider(
        "How are you feeling?",
        ["Very low", "Low", "Okay", "Good", "Great"],
        value="Okay"
    )

    energy = st.select_slider(
        "Energy level",
        ["Almost none", "A little", "Medium", "High"],
        value="Medium"
    )

    challenge = st.text_area(
        "What's taking up space in your mind? (optional)"
    )

    if st.button("Ask Sensei for a next step"):

        prompt = f"""
        Be a kind practical student mentor.

        Mood: {mood}
        Energy: {energy}
        Challenge: {challenge or 'not shared'}

        Give one validating sentence, one tiny action
        and one optional reflection question.

        Do not diagnose or shame.
        If there is danger or self-harm, urge immediate help
        from a trusted adult and local emergency support.
        """

        with st.spinner("Sensei is thinking..."):
            result = ai(
                prompt,
                "It's okay to start small. Take a few comfortable breaths, "
                "drink water and choose one tiny action. "
                "What would make the next 10 minutes a little easier?"
            )

        st.markdown(result)

    with st.expander("Three-minute reset"):

        st.write("Minute 1: relax your shoulders and breathe naturally.")
        st.write("Minute 2: name one thing you can control.")
        st.write(
            "Minute 3: choose a tiny action — open the book, "
            "write one question or take a short walk."
        )

    with st.expander("Reflection journal — saved for this session"):

        entry = st.text_area(
            "One thing I learned / appreciate / will try next",
            key="journal_entry"
        )

        if st.button("Save reflection"):

            if entry.strip():
                st.session_state.journal.append(
                    (
                        datetime.now().strftime("%d %b %H:%M"),
                        entry.strip()
                    )
                )

                st.success("Saved in this session.")

        for stamp, journal_text in reversed(
            st.session_state.journal[-5:]
        ):
            st.caption(stamp)
            st.write(journal_text)

    st.info(
        "If you feel unsafe, overwhelmed for a long time or may hurt yourself, "
        "tell a trusted adult and seek local professional or emergency support. "
        "This is not a crisis service."
    )

# ============================================================
# PROGRESS & REWARDS
# ============================================================

elif page == "Progress & Rewards":

    header(
        "NOTICE YOUR EFFORT",
        "Progress & rewards",
        "Track actions you control — not your worth or comparison with others."
    )

    done = sum(
        task["done"] for task in st.session_state.tasks
    )

    a, b, c = st.columns(3)

    a.metric("Missions completed", done)
    b.metric("Focus sessions", st.session_state.focus_sessions)
    c.metric("Focus minutes", st.session_state.focus_minutes)

    st.subheader("Achievement titles")

    achievements = [
        (
            "First Spark",
            st.session_state.focus_sessions >= 1,
            "Complete your first focus sprint."
        ),
        (
            "Steady Builder",
            st.session_state.focus_sessions >= 5,
            "Complete five focus sprints."
        ),
        (
            "Mission Finisher",
            done >= 5,
            "Complete five missions."
        ),
        (
            "Deep Work Rookie",
            st.session_state.focus_minutes >= 100,
            "Log 100 focus minutes."
        )
    ]

    for title, unlocked, description in achievements:

        st.write(
            ("🟢" if unlocked else "🔒")
            + f" **{title}** — {description}"
        )

    st.subheader("Weekly review")

    if st.button("Create weekly reflection"):

        prompt = f"""
        Student stats:
        {done} missions complete,
        {st.session_state.focus_sessions} focus sessions,
        {st.session_state.focus_minutes} focus minutes.

        Ask 3 kind reflection questions and suggest
        one small improvement for next week.
        """

        st.markdown(
            ai(
                prompt,
                "1. What helped you learn this week?\n"
                "2. What distracted you?\n"
                "3. What is one realistic adjustment for next week?"
            )
        )

# ============================================================
# SETTINGS
# ============================================================

elif page == "Settings":

    header(
        "MAKE YOUR ACADEMY WORK",
        "Settings",
        "Check integrations and manage your session."
    )

    st.write(
        "Gemini SDK:",
        "Available" if genai else "Not installed"
    )

    st.write(
        "Gemini API key:",
        "Configured" if secret("GEMINI_API_KEY")
        else "Not configured"
    )

    st.write(
        "PDF support:",
        "Available" if FPDF else "Not installed"
    )

    if not secret("GEMINI_API_KEY"):

        st.info(
            "Add GEMINI_API_KEY in Streamlit Cloud → "
            "App settings → Secrets. Never paste it into app.py "
            "or public GitHub."
        )

    elif st.button("Test Gemini connection"):

        st.write(
            ai(
                "Reply exactly: Shonen Study Arc connection successful.",
                "Connection test failed."
            )
        )

    st.subheader("Optional Pro access")

    st.caption(
        "This is only a simple session gate, "
        "not payment processing or a secure subscription."
    )

    code = st.text_input(
        "Pro access code",
        type="password"
    )

    if st.button("Unlock Pro"):

        configured = secret("PRO_CODE")

        if configured and code == configured:
            st.session_state.pro = True
            st.success("Unlocked for this session.")

        elif not configured:
            st.warning("No PRO_CODE is configured in Secrets.")

        else:
            st.error("Code did not match.")

    st.write(
        "Pro status:",
        "Active for this session"
        if st.session_state.pro
        else "Not active"
    )

    st.subheader("Privacy and reset")

    st.caption(
        "Tasks, generated notes and reflections use Streamlit session state "
        "and may reset when a session ends. Avoid entering passwords "
        "or highly sensitive personal information."
    )

    if st.button("Clear session tasks, notes and journal"):

        st.session_state.tasks = []
        st.session_state.notes = []
        st.session_state.journal = []
        st.session_state.focus_minutes = 0
        st.session_state.focus_sessions = 0

        st.success("Session data cleared.")

# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:15px;">
    <h3 style="color:#8eb1ff;">⚡ SHONEN STUDY ARC</h3>
    <p class="muted">
        Learn with focus. Train with balance. Grow at your pace.
    </p>
    <p style="color:#7184a8;font-size:12px;">
        Created with passion by Preetam Pawar
    </p>
</div>
""", unsafe_allow_html=True)
