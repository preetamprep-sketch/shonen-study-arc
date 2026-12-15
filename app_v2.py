
import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Shonen Study Arc",
    page_icon="⚔️",
    layout="wide"
)

# Connect to Supabase
try:
    supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )
except Exception:
    st.error("Supabase connection failed. Check your Streamlit Secrets.")
    st.stop()

# Session state
if "user" not in st.session_state:
    st.session_state.user = None

if "page" not in st.session_state:
    st.session_state.page = "Home"

# Styling
st.markdown("""
<style>
.stApp {
    background: #090A0F;
    color: white;
}
.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}
h1, h2, h3 {
    color: #F5B942 !important;
}
.tile {
    background: #171923;
    border: 1px solid #343746;
    border-radius: 16px;
    padding: 25px 15px;
    text-align: center;
    min-height: 120px;
}
.tile h3 {
    color: #F5B942;
}
div.stButton > button {
    border-radius: 12px;
    min-height: 48px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

def get_profile(user_id):
    result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", user_id)
        .single()
        .execute()
    )
    return result.data

def logout():
    st.session_state.user = None
    st.session_state.page = "Home"
    st.rerun()

# LOGIN / REGISTRATION
if not st.session_state.user:

    st.title("⚔️ SHONEN STUDY ARC")
    st.caption("FOCUS • DISCIPLINE • EXCELLENCE")

    login_tab, register_tab = st.tabs(
        ["Student Login", "New Registration"]
    )

    with login_tab:
        st.subheader("Welcome Back")

        email = st.text_input("Email address", key="login_email")
        password = st.text_input(
            "Password", type="password", key="login_password"
        )

        if st.button("Login", use_container_width=True):
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                st.session_state.user = response.user
                st.success("Login successful!")
                st.rerun()

            except Exception as e:
                st.error(f"Login failed: {e}")

    with register_tab:
        st.subheader("Create Your Student Account")

        name = st.text_input("Your name", key="reg_name")
        class_level = st.selectbox(
            "Your class",
            [f"Class {i}" for i in range(6, 13)]
        )
        exam = st.selectbox(
            "Your target",
            ["School", "IIT JEE", "NEET", "Other"]
        )
        email = st.text_input("Email address", key="reg_email")
        password = st.text_input(
            "Create password",
            type="password",
            key="reg_password"
        )

        if st.button("Create Account", use_container_width=True):
            if not name.strip() or not email.strip() or len(password) < 8:
                st.warning(
                    "Enter your name and email. Password must be at least 8 characters."
                )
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

                    if response.session:
                        st.session_state.user = response.user
                        st.success("Account created!")
                        st.rerun()
                    else:
                        st.success(
                            "Registration successful! Check your email "
                            "to confirm your account, then log in."
                        )

                except Exception as e:
                    st.error(f"Registration failed: {e}")

    st.stop()

# STUDENT DASHBOARD
user = st.session_state.user

try:
    profile = get_profile(user.id)
except Exception:
    st.error("Could not load your student profile.")
    st.info("Try logging out and logging in again.")
    if st.button("Logout"):
        logout()
    st.stop()

st.title("⚔️ SHONEN STUDY ARC")
st.caption("YOUR PERSONAL STUDY & DISCIPLINE SYSTEM")

st.success(f"Welcome, {profile.get('display_name') or 'Student'}!")

st.markdown("### Your Student Identity")

st.code(profile["student_id"], language=None)
st.caption("Keep this ID safe. Use your registered email and password to log in.")

st.markdown("---")
st.markdown("### Your Training Ground")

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
    for col, tile in zip(columns, tiles[start:start + 2]):
        emoji, label = tile
        with col:
            st.markdown(
                f'<div class="tile"><h2>{emoji}</h2>'
                f'<h3>{label}</h3></div>',
                unsafe_allow_html=True
            )
            if st.button(
                f"Open {label}",
                key=label,
                use_container_width=True
            ):
                st.session_state.page = label
                st.rerun()

st.markdown("---")

if st.session_state.page == "My Profile":
    st.subheader("My Student Profile")
    st.write("Name:", profile.get("display_name"))
    st.write("Class:", profile.get("class_level"))
    st.write("Target:", profile.get("exam"))
    st.write("Student ID:", profile.get("student_id"))

elif st.session_state.page != "Home":
    st.info(
        f"{st.session_state.page} will be built in the next development phase."
    )

if st.button("Logout"):
    logout()

st.caption("Created by Preetam Pawar")
