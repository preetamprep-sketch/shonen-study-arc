
import os
import re
from datetime import date, datetime
import streamlit as st

try:
    from google import genai
except Exception:
    genai = None

try:
    from fpdf import FPDF
except Exception:
    FPDF = None

st.set_page_config(
    page_title="Shonen Study Arc",
    page_icon="⚡",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
.stApp {
    background: radial-gradient(ellipse at 8% 0%, #172846 0%, #080d18 48%);
    color: #edf4ff;
}
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif;
}
[data-testid="stSidebar"] {
    background: #0b1322;
    border-right: 1px solid #263750;
}
.hero {
    padding: 1.5rem;
    border: 1px solid #2b4566;
    border-radius: 20px;
    background: linear-gradient(120deg,#203e5c99,#392d6999);
    margin-bottom: 1rem;
}
.eyebrow {
    color: #62e6e0;
    text-transform: uppercase;
    letter-spacing: .16em;
    font-size: .72rem;
    font-weight: 800;
}
.hero-title {
    font-size: clamp(2rem,5vw,3.3rem);
    line-height: 1.05;
    font-weight: 800;
    color: white;
    margin: .4rem 0;
}
.hero-copy {
    color: #b8c8de;
    max-width: 720px;
}
.panel {
    background: linear-gradient(145deg,#121e31,#0f1929);
    border: 1px solid #273a56;
    border-radius: 16px;
    padding: 1rem;
}
.muted {
    color: #9aabc3;
    font-size: .85rem;
}
.tag {
    display: inline-block;
    border: 1px solid #31516d;
    color: #8ff2e9;
    background: #102c3a;
    padding: .2rem .55rem;
    border-radius: 99px;
    font-size: .72rem;
}
div.stButton > button,
div.stDownloadButton > button {
    border-radius: 11px;
    border: 1px solid #4a6b91;
    font-weight: 700;
    background: linear-gradient(110deg,#1d4562,#3c3474);
    color: white;
    min-height: 2.6rem;
}
div[data-testid="stMetric"] {
    background: #111d30;
    border: 1px solid #263b58;
    border-radius: 14px;
    padding: .8rem;
}
.stTextInput input,
.stTextArea textarea {
    background: #101b2d !important;
    color: #f3f7ff !important;
    border-color: #314763 !important;
}
@media(max-width:700px) {
    .hero { padding: 1.05rem; }
    .hero-copy { font-size: .92rem; }
}
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# -------------------- HELPERS --------------------

def secret(name, default=""):
    try:
        return str(st.secrets.get(name, default) or default)
    except Exception:
        return os.getenv(name, default)

def ai(prompt, fallback):
    key = secret("GEMINI_API_KEY")

    if not key or genai is None:
        return fallback

    model = secret("GEMINI_MODEL", "gemini-3.5-flash-lite")

    try:
        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model=model,
            contents=prompt
        )
        return (getattr(response, "text", "") or "").strip() or fallback

    except Exception as exc:
        st.warning(
            "Gemini request failed. Check your API key and model in Secrets. "
            + str(exc)[:180]
        )
        return fallback

def header(kicker, title, subtitle):
    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">{kicker}</div>
            <div class="hero-title">{title}</div>
            <div class="hero-copy">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

def slug(s):
    return re.sub(
        r"[^a-zA-Z0-9_-]+",
        "-",
        s
    ).strip("-").lower() or "study-arc"

def pdf_bytes(title, body):
    if FPDF is None:
        return None

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(
        0, 10,
        title.encode("latin-1", "replace").decode("latin-1")
    )

    pdf.ln(3)
    pdf.set_font("Helvetica", size=10)

    for line in body.splitlines():
        safe_line = (line or " ").encode(
            "latin-1", "replace"
        ).decode("latin-1")

        pdf.multi_cell(0, 6, safe_line)

    return bytes(pdf.output())

def downloads(title, body):
    st.download_button(
        "Download TXT",
        body,
        file_name=slug(title) + ".txt",
        mime="text/plain",
        use_container_width=True
    )

    data = pdf_bytes(title, body)

    if data:
        st.download_button(
            "Download PDF",
            data,
            file_name=slug(title) + ".pdf",
            mime="application/pdf",
            use_container_width=True
        )
    else:
        st.caption("Install fpdf2 to enable PDF downloads.")

# -------------------- SESSION DATA --------------------

defaults = {
    "profile": {
        "name": "",
        "class": "Class 9",
        "exam": "School / CBSE",
        "goal": "Build strong fundamentals",
        "minutes": 180
    },
    "tasks": [],
    "notes": [],
    "focus_minutes": 0,
    "focus_sessions": 0,
    "journal": [],
    "pro": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# -------------------- SIDEBAR --------------------

with st.sidebar:

    st.markdown("## ⚡ SHONEN STUDY ARC")
    st.caption("Train your mind. Build your future.")

    page = st.radio(
        "ACADEMY",
        [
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
    )

    st.divider()

    st.write(
        f"Welcome, **{st.session_state.profile['name'] or 'Student'}**"
    )

    st.caption(
        f"{st.session_state.profile['class']} · "
        f"{st.session_state.profile['exam']}"
    )

    st.metric(
        "Focus minutes",
        st.session_state.focus_minutes
    )

# -------------------- HOME --------------------

if page == "Home":

    header(
        "YOUR PERSONAL LEARNING HQ",
        "Welcome to your next arc. ⚡",
        "A calm, organised space for school learning, competitive preparation, fitness and mindset."
    )

    done = sum(
        task["done"] for task in st.session_state.tasks
    )

    cols = st.columns(4)

    values = [
        ("Focus minutes", st.session_state.focus_minutes),
        ("Focus sessions", st.session_state.focus_sessions),
        ("Open missions", sum(
            not task["done"] for task in st.session_state.tasks
        )),
        ("Completed missions", done)
    ]

    for col, (label, value) in zip(cols, values):
        col.metric(label, value)

    st.subheader("Today's quick start")

    a, b, c = st.columns(3)

    a.markdown("""
    <div class="panel">
        <span class="tag">STUDY</span>
        <h3>One clear target</h3>
        <p class="muted">Turn a chapter into a 25-minute action.</p>
    </div>
    """, unsafe_allow_html=True)

    b.markdown("""
    <div class="panel">
        <span class="tag">FOCUS</span>
        <h3>Enter the arena</h3>
        <p class="muted">One task, one sprint, one proper break.</p>
    </div>
    """, unsafe_allow_html=True)

    c.markdown("""
    <div class="panel">
        <span class="tag">MINDSET</span>
        <h3>Reset your energy</h3>
        <p class="muted">Reflect without judging yourself.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Your current arc")

    st.write("**Goal:**", st.session_state.profile["goal"])

    st.write(
        "**Daily study target:**",
        st.session_state.profile["minutes"],
        "minutes"
    )

    st.info(
        "✨ The 1% Rule: on difficult days, complete one tiny action. "
        "Consistency beats a perfect plan."
    )

    st.subheader("Mission board")

    if not st.session_state.tasks:
        st.caption("No missions yet. Add one in Mission Planner.")

    for i, task in enumerate(st.session_state.tasks):

        col1, col2 = st.columns([5, 1])

        col1.write(
            ("✅ " if task["done"] else "⬜ ")
            + f"**{task['title']}** · "
            + f"{task['subject']} · {task['minutes']} min"
        )

        if not task["done"] and col2.button(
            "Done", key=f"home_done{i}"
        ):
            task["done"] = True
            st.rerun()

# -------------------- PROFILE --------------------

elif page == "My Profile":

    header(
        "SET YOUR BASELINE",
        "Your student profile",
        "Set a realistic goal and daily study target."
    )

    p = st.session_state.profile

    with st.form("profile"):

        name = st.text_input(
            "What should we call you?",
            p["name"]
        )

        classes = [
            "Class 6", "Class 7", "Class 8",
            "Class 9", "Class 10", "Class 11",
            "Class 12", "Dropper", "Other"
        ]

        cls = st.selectbox(
            "Class",
            classes,
            index=classes.index(p["class"])
            if p["class"] in classes else 3
        )

        exam = st.selectbox(
            "Preparation track",
            [
                "School / CBSE",
                "IIT JEE",
                "NEET",
                "School + JEE",
                "School + NEET",
                "Other"
            ]
        )

        goal = st.text_input("Main goal", p["goal"])

        minutes = st.slider(
            "Daily study target (minutes)",
            30, 600, p["minutes"], 15
        )

        if st.form_submit_button("Save profile"):

            st.session_state.profile = {
                "name": name,
                "class": cls,
                "exam": exam,
                "goal": goal,
                "minutes": minutes
            }

            st.success("Profile saved for this session.")

# -------------------- MISSION PLANNER --------------------

elif page == "Mission Planner":

    header(
        "TURN INTENTION INTO ACTION",
        "Mission planner",
        "Break big goals into small, finishable actions. Leave room for breaks."
    )

    with st.form("addtask", clear_on_submit=True):

        title = st.text_input(
            "Mission",
            placeholder="e.g. Revise Motion — solve 10 numericals"
        )

        c1, c2, c3 = st.columns(3)

        subject = c1.selectbox(
            "Subject",
            [
                "Mathematics", "Physics", "Chemistry",
                "Biology", "Science", "Social Science",
                "English", "Revision", "Other"
            ]
        )

        mins = c2.number_input(
            "Minutes", 5, 240, 25, 5
        )

        priority = c3.selectbox(
            "Priority", ["High", "Medium", "Low"]
        )

        if st.form_submit_button("＋ Add mission"):

            if title.strip():

                st.session_state.tasks.append({
                    "title": title.strip(),
                    "subject": subject,
                    "minutes": int(mins),
                    "priority": priority,
                    "done": False
                })

                st.success("Mission added.")

            else:
                st.warning("Enter a mission name.")

    st.subheader("Your missions")

    for i, task in enumerate(st.session_state.tasks):

        c1, c2 = st.columns([5, 1])

        c1.write(
            f"{'✅' if task['done'] else '⬜'} "
            f"**{task['title']}** — {task['subject']} · "
            f"{task['minutes']} min · {task['priority']}"
        )

        if not task["done"] and c2.button(
            "Complete", key=f"task{i}"
        ):
            task["done"] = True
            st.rerun()

    st.divider()

    st.subheader("Smart study block builder")

    hours = st.slider("Available study hours", 1, 10, 3)

    weak = st.text_input(
        "Subject needing extra attention",
        "Mathematics"
    )

    energy = st.select_slider(
        "Today's energy",
        ["Low", "Medium", "High"],
        value="Medium"
    )

    if st.button("Build my study blocks"):

        total = hours * 60

        blocks = [
            ("Deep learning", int(total * .4), weak),
            ("Question practice", int(total * .3), weak),
            ("Second subject", int(total * .2), "Another subject"),
            ("Active recall", total - int(total * .9), "Today's learning")
        ]

        for label, duration, topic in blocks:
            st.write(
                f"**{label}: {duration} min** — {topic}"
            )

        st.caption(
            f"Energy: {energy}. Take short breaks between blocks."
        )

# -------------------- FOCUS ARENA --------------------

elif page == "Focus Arena":

    header(
        "FOCUS IS A TRAINABLE SKILL",
        "Focus arena",
        "Choose a sprint, put distractions away and focus on one task."
    )

    duration = st.select_slider(
        "Sprint length (minutes)",
        [15, 20, 25, 30, 45, 50, 60],
        value=25
    )

    task = st.text_input(
        "Focus task",
        "One chapter / assignment"
    )

    st.markdown("""
    <div class="panel">
        <span class="tag">FOCUS RULE</span>
        <h3>One tab. One task.</h3>
        <p class="muted">
        If a distraction appears, jot it down and return to the task.
        </p>
    </div>
    """, unsafe_allow_html=True)

    timer_html = f"""
    <div style="background:#111d30;border:1px solid #2c4563;
    border-radius:18px;padding:20px;text-align:center;color:#f4f8ff">

    <div style="color:#62e6e0;letter-spacing:3px;font-size:12px;
    font-weight:800">FOCUS COUNTDOWN</div>

    <div id="clock" style="font-family:monospace;font-size:60px;
    font-weight:800;margin:10px">{duration:02d}:00</div>

    <div id="state" style="color:#9aabc3">
    Ready when you are
    </div>

    <div style="display:flex;gap:10px;justify-content:center;
    margin-top:14px;flex-wrap:wrap">

    <button id="start" style="padding:10px 20px;border:0;
    border-radius:9px;background:#235a67;color:white">Start</button>

    <button id="pause" style="padding:10px 20px;border:0;
    border-radius:9px;background:#293b55;color:white">Pause</button>

    <button id="reset" style="padding:10px 20px;border:0;
    border-radius:9px;background:#293b55;color:white">Reset</button>

    </div></div>

    <script>
    (() => {{
        let left = {duration} * 60;
        let run = false;
        let timer = null;

        const root = document.currentScript.parentElement;
        const clock = root.querySelector('#clock');
        const state = root.querySelector('#state');

        function draw() {{
            clock.textContent =
                String(Math.floor(left / 60)).padStart(2,'0')
                + ':' +
                String(left % 60).padStart(2,'0');
        }}

        function stop() {{
            clearInterval(timer);
            run = false;
        }}

        root.querySelector('#start').onclick = () => {{
            if (run) return;
            run = true;
            state.textContent = 'Focus sprint in progress';

            timer = setInterval(() => {{
                left--;
                draw();

                if (left <= 0) {{
                    stop();
                    state.textContent = 'Sprint complete — take a break!';
                }}
            }}, 1000);
        }};

        root.querySelector('#pause').onclick = () => {{
            stop();
            state.textContent = 'Paused';
        }};

        root.querySelector('#reset').onclick = () => {{
            stop();
            left = {duration} * 60;
            draw();
            state.textContent = 'Ready when you are';
        }};

        draw();
    }})();
    </script>
    """

    st.components.v1.html(timer_html, height=230)

    st.caption(
        "Timer runs in the browser. Log only after you finish; "
        "logging is not automatic."
    )

    if st.button("＋ Log completed sprint"):

        st.session_state.focus_sessions += 1
        st.session_state.focus_minutes += duration

        st.success(
            f"Logged {duration} focus minutes. Nice work!"
        )

    st.write(
        "After a sprint: stand up, drink water, relax your eyes "
        "and choose the next task."
    )
    
elif page == "NCERT Study Lab":
    header(
        "UNDERSTAND • RECALL • APPLY",
        "NCERT study lab",
        "Generate notes and revision aids. Verify generated content against your textbook."
    )

    c1, c2 = st.columns(2)

    cls = c1.selectbox(
        "Class",
        ["Class 6", "Class 7", "Class 8", "Class 9", "Class 10", "Class 11", "Class 12"],
        index=3
    )

    subject = c2.selectbox(
        "Subject",
        ["Science", "Mathematics", "Social Science", "English", "Biology", "Physics", "Chemistry"]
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
        "Include activities, textbook boxes and key terms where relevant",
        True
    )

    if st.button("Create study material"):
        if not chapter.strip():
            st.warning("Enter a chapter name.")
        else:
            prompt = f"""Act as a careful CBSE/NCERT study tutor.
Create {kind} for {cls}, {subject}, topic {chapter}.

Include:
- Key definitions
- Important concepts
- Examples
- Formulas and dates where relevant
- Common mistakes
- Exam-focused points

{'Include relevant activities, information boxes and key terms.' if boxes else ''}

Use clear headings. Do not claim to reproduce every textbook line.
Mark uncertain textbook alignment for checking."""

            result = ai(
                prompt,
                "Gemini is not connected. Add GEMINI_API_KEY in Streamlit Secrets to generate notes."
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

    topic = st.text_input("Topic", "")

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
            prompt = f"""Create a {resource} for {track},
subject {subject}, topic {topic}, level {level}.

Define formula symbols and SI units.
For DPP create 8 original questions with answer key and solutions.
Never label generated questions as official previous-year questions.
Avoid ambiguous questions."""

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
        5,
        60,
        20,
        5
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
        prompt = f"""Create a safe age-appropriate general movement session:
goal {goal}, {duration} minutes, equipment {equipment},
effort {effort}, avoid {avoid or 'none supplied'}.

Include warm-up, main block, cool-down and rest.
No maximal lifting, extreme dieting or exercising through pain.
Tell the student to stop for pain, dizziness or unusual breathlessness
and seek trusted adult/professional guidance if injured."""

        fallback = f"""### {duration}-minute movement session

1. Warm up gently for 4 minutes.
2. Main block for {max(3, duration - 8)} minutes:
   comfortable walking, chair squats, wall push-ups and gentle mobility.
   Rest between moves.
3. Cool down for 4 minutes.

Keep effort comfortable; stop if you feel pain, dizziness
or unusual breathlessness."""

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

elif page == "Sensei Corner":
    header(
        "MINDSET • REFLECTION • RESET",
        "Sensei corner",
        "Pause, reflect and choose a small next step. No judgement."
    )

    st.markdown(
        '<div class="panel">'
        '<span class="tag">SENSEI NOTE</span>'
        '<h3>You do not need to win the whole day.</h3>'
        '<p class="muted">Choose the next helpful action. '
        'A difficult day is not a failed identity.</p>'
        '</div>',
        unsafe_allow_html=True
    )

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
        prompt = f"""Be a kind practical student mentor.
Mood: {mood}
Energy: {energy}
Challenge: {challenge or 'not shared'}

Give one validating sentence, one tiny action and
one optional reflection question.

Do not diagnose or shame.
If there is danger or self-harm, urge immediate help
from a trusted adult and local emergency support."""

        st.markdown(
            ai(
                prompt,
                "It's okay to start small. Take a few comfortable breaths, "
                "drink water and choose one tiny action. "
                "What would make the next 10 minutes a little easier?"
            )
        )

    with st.expander("Three-minute reset"):
        st.write(
            "Minute 1: relax your shoulders and breathe naturally."
        )
        st.write(
            "Minute 2: name one thing you can control."
        )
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
        "If you feel unsafe, overwhelmed for a long time or may hurt "
        "yourself, tell a trusted adult and seek local professional "
        "or emergency support. This is not a crisis service."
    )

elif page == "Progress & Rewards":
    header(
        "NOTICE YOUR EFFORT",
        "Progress & rewards",
        "Track actions you control — not your worth, rank or comparison with others."
    )

    done = sum(
        task["done"] for task in st.session_state.tasks
    )

    a, b, c = st.columns(3)

    a.metric("Missions completed", done)
    b.metric(
        "Focus sessions",
        st.session_state.focus_sessions
    )
    c.metric(
        "Focus minutes",
        st.session_state.focus_minutes
    )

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
        stats_prompt = f"""Student stats:
{done} missions complete,
{st.session_state.focus_sessions} focus sessions,
{st.session_state.focus_minutes} focus minutes.

Ask 3 kind reflection questions and suggest
one small improvement for next week."""

        st.markdown(
            ai(
                stats_prompt,
                "1. What helped you learn this week?\n"
                "2. What distracted you?\n"
                "3. What is one realistic adjustment for next week?"
            )
        )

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
            st.warning(
                "No PRO_CODE is configured in Secrets."
            )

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
        "Tasks, generated notes and reflections use Streamlit "
        "session state and may reset when a session ends. "
        "Avoid entering passwords or highly sensitive personal information."
    )

    if st.button("Clear session tasks, notes and journal"):
        st.session_state.tasks = []
        st.session_state.notes = []
        st.session_state.journal = []
        st.session_state.focus_minutes = 0
        st.session_state.focus_sessions = 0

        st.success("Session data cleared.")

# -------------------------------
# FOOTER
# -------------------------------

st.markdown("---")

st.caption(
    "Shonen Study Arc • Learn with focus. "
    "Train with balance. Grow at your pace."
)        
