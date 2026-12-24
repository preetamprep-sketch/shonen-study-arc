from streamlit_local_storage import LocalStorage
import json
from google import genai
from spellchecker import SpellChecker
import textwrap
import time
import streamlit as st
from supabase import create_client
from fpdf import FPDF
from datetime import date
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


# ---------- PREMIUM SHONEN STUDY ARC INTRO ----------

if "intro_done" not in st.session_state:
    st.session_state.intro_done = False

if not st.session_state.intro_done:

    splash_html = """
    <style>
    .arc-splash {
        min-height: 82vh;
        background: radial-gradient(ellipse at center, #28200F, #111017 50%, #07080D);
        border: 1px solid rgba(245,158,11,0.3);
        border-radius: 24px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 35px 20px;
        box-shadow: 0 0 45px rgba(245,158,11,0.1);
    }
    .arc-eyebrow {
        color: #FBBF24;
        font-size: 12px;
        letter-spacing: 5px;
        font-weight: bold;
        margin-bottom: 25px;
    }
    .arc-title {
        color: #FFFFFF;
        font-family: Georgia, serif;
        font-size: clamp(42px, 8vw, 76px);
        font-weight: 900;
        letter-spacing: 8px;
        margin: 0;
    }
    .arc-subtitle {
        color: #F59E0B;
        font-family: Georgia, serif;
        font-size: clamp(30px, 6vw, 55px);
        font-weight: bold;
        letter-spacing: 4px;
        margin: 0 0 25px 0;
    }
    .arc-line {
        width: 130px;
        height: 2px;
        background: #F59E0B;
        margin: 12px auto 25px;
    }
    .arc-quote {
        color: white;
        font-family: Georgia, serif;
        font-size: 20px;
        letter-spacing: 2px;
    }
    .arc-tagline {
        color: #A1A1AA;
        font-size: 12px;
        letter-spacing: 3px;
    }
    .arc-creator-label {
        color: #A1A1AA;
        font-size: 10px;
        letter-spacing: 4px;
        margin-top: 50px;
    }
    .arc-creator-name {
        color: #FBBF24;
        font-family: Georgia, serif;
        font-size: 25px;
        font-weight: bold;
        letter-spacing: 4px;
        margin-top: 10px;
    }
    .arc-version {
        color: #71717A;
        font-size: 10px;
        letter-spacing: 2px;
        margin-top: 20px;
    }
    </style>

    <div class="arc-splash">
        <div class="arc-eyebrow">
            ✦ THE ULTIMATE STUDY EXPERIENCE ✦
        </div>
        <h1 class="arc-title">SHONEN</h1>
        <h2 class="arc-subtitle">STUDY ARC</h2>
        <div class="arc-line"></div>
        <div class="arc-quote">RISE ABOVE DISTRACTIONS</div>
        <div class="arc-tagline">
            FOCUS | DISCIPLINE | EXCELLENCE
        </div>
        <div class="arc-creator-label">
            DESIGNED &amp; CREATED BY
        </div>
        <div class="arc-creator-name">
            PREETAM PAWAR
        </div>
        <div class="arc-version">
            YOUR JOURNEY. YOUR DISCIPLINE. YOUR LEGACY.
        </div>
    </div>
    """

    st.markdown(textwrap.dedent(splash_html), unsafe_allow_html=True)

    time.sleep(5)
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
.stApp {
    background: #090A0F;
    color: #F4F4F5;
}
.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
h1, h2, h3 {
    color: #F5B942 !important;
}
p, label, span {
    color: #E5E7EB;
}
.arc-card {
    background: #171923;
    border: 1px solid #343746;
    border-radius: 16px;
    padding: 18px;
    text-align: center;
    min-height: 112px;
}
.arc-card h2 {
    margin: 0;
    font-size: 32px;
}
.arc-card h3 {
    font-size: 15px;
    margin-top: 8px;
}
div.stButton > button {
    border-radius: 10px;
    min-height: 45px;
    font-weight: 600;
    border: 1px solid #3A3D4B;
}
div.stButton > button:hover {
    border-color: #F5B942;
    color: #F5B942;
}
.student-id {
    background: #171923;
    border: 1px solid #F5B942;
    padding: 15px;
    border-radius: 12px;
    text-align: center;
    font-size: 23px;
    font-weight: bold;
    color: #F5B942;
    letter-spacing: 2px;
}
.small-note {
    color: #A1A1AA;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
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
# 6. STUDENT PROFILE
# --------------------------------------------------


# --------------------------------------------------
# MY PROFILE
# --------------------------------------------------


# --------------------------------------------------
# 12. MY PROFILE
# --------------------------------------------------

elif st.session_state.page == "My Profile":

    st.title("My Student Profile")

    if st.session_state.is_guest:

        st.info("You are using Guest Mode.")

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
# 7. PDF GENERATOR
# --------------------------------------------------

def clean_pdf_text(value):
    return str(value).encode(
        "latin-1", errors="replace"
    ).decode("latin-1")

def create_pdf(title, content):
    class StudyPDF(FPDF):
        def header(self):
            self.set_font("Arial", "B", 10)
            self.set_text_color(35, 55, 90)
            self.cell(0, 8, "SHONEN STUDY ARC", align="L")
            self.ln(12)

        def footer(self):
            self.set_y(-15)
            self.set_font("Arial", "I", 8)
            self.set_text_color(120, 120, 120)
            self.cell(
                0, 10,
                f"Created by Preetam Pawar | Page {self.page_no()}",
                align="C"
            )

    pdf = StudyPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    pdf.set_font("Arial", "B", 20)
    pdf.set_text_color(30, 55, 95)
    pdf.multi_cell(0, 12, clean_pdf_text(title))
    pdf.ln(5)

    pdf.set_draw_color(220, 165, 60)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(8)

    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(35, 35, 35)

    for line in str(content).splitlines():
        if line.strip().startswith("#"):
            pdf.ln(3)
            pdf.set_font("Arial", "B", 14)
            pdf.set_text_color(35, 55, 90)
            pdf.multi_cell(0, 8, clean_pdf_text(line.strip("# ")))
            pdf.set_font("Arial", "", 11)
            pdf.set_text_color(35, 35, 35)
        elif line.strip():
            pdf.multi_cell(0, 7, clean_pdf_text(line))
        else:
            pdf.ln(3)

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
# 10. SIDEBAR
# --------------------------------------------------

with st.sidebar:
   if st.session_state.user_id:
    st.divider()
    st.caption(f"Logged in: {st.session_state.user_email}")

    if st.button("🚪 Logout", use_container_width=True):
        logout()
    st.title("⚔️ STUDY ARC")

    if st.session_state.is_guest:
    st.write("Welcome, Guest! Start your journey.")

else:
    st.write(
        f"Welcome back, {profile.get('display_name', 'Student')}!"
    )

    st.caption("YOUR STUDENT ID")

    st.code(profile.get("student_id", "Not generated"))

    st.divider()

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

    for item in navigation:
        if st.button(item, use_container_width=True):
            st.session_state.page = item
            st.rerun()

    st.divider()

    if st.button("Logout", use_container_width=True):
        logout()

    st.caption("Created by Preetam Pawar")

# --------------------------------------------------
# 11. HOME DASHBOARD
# --------------------------------------------------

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

if st.session_state.page == "Home":

    st.title("Your Training Ground")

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

elif st.session_state.page == "Timetable Studio":

    st.title("📅 Timetable Studio")

    st.write("Create and save your daily study timetable.")

    study_date = st.date_input(
        "Timetable date", value=date.today()
    )

    timetable_text = st.text_area(
        "Write your timetable",
        height=250,
        placeholder=(
            "6:00 AM - Wake up\n"
            "7:00 AM - Mathematics\n"
            "9:00 AM - School\n"
            "5:00 PM - Science revision"
        )
    )

    if st.button("Save Timetable", use_container_width=True):

        if not timetable_text.strip():
            st.warning("Please enter your timetable first.")
        else:
            try:
                supabase.table("timetables").insert({
                    "user_id": st.session_state.user_id,
                    "schedule": {
                        "date": str(study_date),
                        "content": timetable_text
                    }
                }).execute()

                st.success("Your timetable has been saved!")

            except Exception as e:
                st.error("Could not save timetable.")
                st.code(str(e))

    st.divider()

    st.subheader("Download Timetable PDF")

    if timetable_text.strip():
        pdf_data = create_pdf(
            "My Daily Study Timetable",
            f"Date: {study_date}\n\n{timetable_text}"
        )

        st.download_button(
            "Download PDF",
            data=pdf_data,
            file_name="Shonen_Study_Timetable.pdf",
            mime="application/pdf",
            use_container_width=True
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
