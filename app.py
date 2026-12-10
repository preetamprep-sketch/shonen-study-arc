import streamlit as st
from google import genai
from fpdf import FPDF
from datetime import date
import time

st.set_page_config(page_title="SHONEN STUDY ARC | Preetam Pawar", page_icon="📜", layout="wide")

st.markdown("""
<style>
    .block-container { padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1050px; }
    h1, h2, h3 { color: #1C1917 !important; font-family: 'Georgia', serif; }
    p, label, span, div { color: #1C1917; }

    /* Aesthetic Hero & Creator Signature Banner */
    .hero-box {
        background: linear-gradient(135deg, #F4EFE6 0%, #EFE6D5 100%);
        border: 1px solid #E2D6C1;
        border-radius: 18px;
        padding: 24px 20px;
        text-align: center;
        margin-bottom: 18px;
        box-shadow: 0 6px 20px rgba(28, 25, 23, 0.06);
    }
    .hero-title { font-family: 'Georgia', serif; font-size: 2rem; font-weight: 800; color: #1C1917; letter-spacing: 0.5px; margin: 0; }
    .hero-sub { font-size: 0.92rem; color: #57534E; margin-top: 6px; font-style: italic; }
    .creator-badge {
        display: inline-block;
        margin-top: 12px;
        padding: 5px 14px;
        background: #1C1917;
        color: #FDFBF7 !important;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    /* Square Navigation Cards & Buttons */
    .stButton>button {
        width: 100%;
        min-height: 74px;
        background: #F4EFE6 !important;
        color: #1C1917 !important;
        border: 1.5px solid #D6CBB8 !important;
        border-radius: 14px !important;
        padding: 10px 8px !important;
        font-weight: 700 !important;
        font-size: 0.92rem !important;
        box-shadow: 0 4px 10px rgba(28, 25, 23, 0.05);
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background: #1C1917 !important;
        color: #FDFBF7 !important;
        border-color: #1C1917 !important;
        transform: translateY(-2px);
    }
</style>
""", unsafe_allow_html=True)

SVG_PHYSIQUE = '<svg viewBox="0 0 400 160" xmlns="http://w3.org" style="border-radius:14px; border:1px solid #E7E0D2;"><rect width="400" height="160" fill="#F4EFE6"/><circle cx="200" cy="64" r="40" fill="none" stroke="#D97706" stroke-width="2.5" stroke-dasharray="6 4"/><circle cx="200" cy="46" r="9" fill="#1C1917"/><path d="M176 61 L224 61 L214 102 L186 102 Z" fill="#D97706"/><text x="200" y="132" font-family="Georgia, serif" font-size="13" font-weight="bold" fill="#1C1917" text-anchor="middle">Aesthetic Physique &amp; Vitality</text><text x="200" y="149" font-family="sans-serif" font-size="10" fill="#78716C" text-anchor="middle">DISCIPLINED BODY • SHARP MIND</text></svg>'
SVG_ANIME_DESK = '<svg viewBox="0 0 400 160" xmlns="http://w3.org" style="border-radius:14px; border:1px solid #E7E0D2;"><rect width="400" height="160" fill="#F4EFE6"/><circle cx="315" cy="40" r="20" fill="#FDE68A"/><rect x="65" y="120" width="270" height="8" rx="4" fill="#A8A29E"/><rect x="140" y="100" width="55" height="20" rx="3" fill="#FDFBF7" stroke="#1C1917" stroke-width="2"/><path d="M115 120 L115 66 L142 54" fill="none" stroke="#D97706" stroke-width="3.5"/><text x="200" y="148" font-family="Georgia, serif" font-size="13" font-weight="bold" fill="#1C1917" text-anchor="middle">Quiet Study Sanctuary • Deep Focus</text></svg>'
SVG_IIT_GATE = '<svg viewBox="0 0 400 160" xmlns="http://w3.org" style="border-radius:14px; border:1px solid #E7E0D2;"><rect width="400" height="160" fill="#F4EFE6"/><path d="M155 62 Q200 26 245 62 Z" fill="#D97706"/><rect x="115" y="62" width="170" height="52" rx="4" fill="#FDFBF7" stroke="#1C1917" stroke-width="2"/><rect x="188" y="86" width="24" height="28" fill="#D97706"/><text x="200" y="138" font-family="Georgia, serif" font-size="13" font-weight="bold" fill="#1C1917" text-anchor="middle">Dream Campus: IIT &amp; AIIMS</text><text x="200" y="153" font-family="sans-serif" font-size="10" fill="#78716C" text-anchor="middle">ONE CONSISTENT DPP EVERY DAY</text></svg>'

TIME_SLOTS = [f"{12 if h % 12 == 0 else h % 12}:{m:02d} {'AM' if h < 12 else 'PM'}" for h in range(24) for m in (0, 30)]
for k, v in [("scheduled_tasks", []), ("ncert_cache", {}), ("ai_uses", 0), ("is_pro", False), ("active_page", "home")]:
    if k not in st.session_state: st.session_state[k] = v

@st.cache_resource
def get_global_tracker(): return {"day": str(date.today()), "total_calls": 0}

tracker = get_global_tracker()
if tracker["day"] != str(date.today()): tracker["day"], tracker["total_calls"] = str(date.today()), 0

FREE_LIMIT, GLOBAL_DAILY_MAX = 3, 60

def create_pdf(title, content):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, title, ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 7, content.encode("latin-1", "replace").decode("latin-1"))
    return bytes(pdf.output())

def ask_gemini(api_key, prompt, system_instruction=None, count_usage=True):
    if count_usage and not st.session_state.is_pro:
        if tracker["total_calls"] >= GLOBAL_DAILY_MAX:
            st.warning("🌙 Daily community limit reached! Enter an **S-Rank Pro Code** in the sidebar (`>`).")
            return ""
        if st.session_state.ai_uses >= FREE_LIMIT:
            st.warning(f"⚡ Free preview limit reached ({FREE_LIMIT}/{FREE_LIMIT} uses). Enter an **S-Rank Pro Code** in the sidebar (`>`)!")
            return ""
    client = genai.Client(api_key=api_key.strip())
    config = {"system_instruction": system_instruction} if system_instruction else None
    last_err = ""
    for m_name in ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.5-flash-lite"]:
        try:
            reply = client.models.generate_content(model=m_name, contents=prompt, config=config).text
            if count_usage: st.session_state.ai_uses += 1; tracker["total_calls"] += 1
            return reply
        except Exception as e:
            last_err = str(e); continue
    st.error(f"⚠️ API Message: {last_err}")
    return ""

def get_ncert_chapters(api_key, cls, sub):
    cache_key = f"{cls}_{sub}"
    if cache_key in st.session_state.ncert_cache: return st.session_state.ncert_cache[cache_key]
    if not api_key: return ["✍️ Custom Chapter..."]
    res = ask_gemini(api_key, f"List ONLY the official NCERT textbook chapter names for {cls} {sub} in India, one per line, no numbers or bullets.", count_usage=False)
    if not res: return ["✍️ Custom Chapter..."]
    chaps = [line.strip("-•1234567890. ") for line in res.splitlines() if line.strip()] + ["✍️ Custom Chapter..."]
    st.session_state.ncert_cache[cache_key] = chaps
    return chaps

with st.sidebar:
    st.title("📜 STUDY HUD")
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("🟢 AI Core Active")
    else: api_key = st.text_input("🔑 Gemini API Key:", type="password")
    st.divider()
    if st.session_state.is_pro: st.success("👑 **S-RANK PRO UNLOCKED**")
    else:
        st.info(f"⚡ **Free Uses Left:** {max(0, FREE_LIMIT - st.session_state.ai_uses)} / {FREE_LIMIT}")
        code_in = st.text_input("🎟️ S-Rank Pro Code:", type="password")
        if code_in:
            if code_in.strip() == st.secrets.get("PRO_CODE", "SRANK2027"): st.session_state.is_pro = True; st.rerun()
            else: st.error("Invalid Code")
    st.divider()
    st.caption("Created by **Preetam Pawar**")

# --- AESTHETIC HERO HEADER & CREATOR SIGNATURE ---
st.markdown("""
<div class="hero-box">
    <div class="hero-title">📜 SHONEN STUDY ARC</div>
    <div class="hero-sub">"Master your routine, sharpen your mind, and build unstoppable discipline."</div>
    <div class="creator-badge">✨ Crafted by Preetam Pawar</div>
</div>
""", unsafe_allow_html=True)

# --- 5 SQUARE NAVIGATION CARDS (FIT IN SINGLE VIEW, ZERO SCROLLING) ---
r1_c1, r1_c2, r1_c3 = st.columns(3)
with r1_c1:
    if st.button("🌅\nMorning Arc\n& Physique", key="nav_1"): st.session_state.active_page = "tab1"; st.rerun()
with r1_c2:
    if st.button("🔒\nDeep Focus\nDomain", key="nav_2"): st.session_state.active_page = "tab2"; st.rerun()
with r1_c3:
    if st.button("📚\nAcademy Zone\n(Class 1–12)", key="nav_3"): st.session_state.active_page = "tab3"; st.rerun()

r2_c1, r2_c2 = st.columns(2)
with r2_c1:
    if st.button("🏛️\nIIT-JEE & NEET\nArena", key="nav_4"): st.session_state.active_page = "tab4"; st.rerun()
with r2_c2:
    if st.button("🌙\nSensei Mentor\n& Mindset", key="nav_5"): st.session_state.active_page = "tab5"; st.rerun()

st.divider()

with st.expander("👤 Student Profile Setup (Age, Gender, Class & Exam Target)", expanded=(st.session_state.active_page == "home")):
    p1, p2, p3, p4 = st.columns(4)
    with p1: user_age = st.number_input("Age:", 5, 25, 16)
    with p2: user_gender = st.selectbox("Gender:", ["Male", "Female", "Prefer not to say"])
    with p3: user_class = st.selectbox("Current Class (NCERT):", [f"Class {i}" for i in range(1, 13)], index=10)
    with p4: exam_prep = st.selectbox("Competitive Prep:", ["None (School Focus)", "JEE (Engineering)", "NEET (Medical)"])
    c_num = int(user_class.split()[1])
    if c_num <= 5: subjects = ["Mathematics", "EVS / The World Around Us", "English", "Hindi"]
    elif c_num <= 10: subjects = ["Science", "Mathematics", "Social Science", "English", "Computer Science"]
    elif exam_prep == "JEE (Engineering)": subjects = ["Physics", "Chemistry", "Mathematics", "English", "Computer Science"]
    elif exam_prep == "NEET (Medical)": subjects = ["Physics", "Chemistry", "Biology", "English"]
    else: subjects = ["Physics", "Chemistry", "Mathematics", "Biology", "English", "Computer Science", "Economics", "History"]

page = st.session_state.active_page

if page == "home":
    st.info("👆 **Tap any of the 5 squares above** to open your Timetable, Deep Focus Timer, NCERT Academy, JEE/NEET Arena, or Sensei Mentor!")

elif page == "tab1":
    sub_tt, sub_fit = st.tabs(["📅 Daily Smart Timetable", "💪 Physical Training Arc"])
    with sub_tt:
        t1, t2 = st.columns(2)
        with t1:
            wake_time = st.selectbox("Wake-Up Time:", TIME_SLOTS, index=11)
            school_start = st.selectbox("School / Coaching Start:", TIME_SLOTS, index=16)
            school_end = st.selectbox("School / Coaching End:", TIME_SLOTS, index=29)
            sleep_time = st.selectbox("Sleep Time:", TIME_SLOTS, index=45)
        with t2:
            target_sub = st.selectbox("Primary Subject Today:", subjects)
            chap_pick = st.selectbox("NCERT Chapter:", get_ncert_chapters(api_key, user_class, target_sub), key="t1_c")
            final_chapter = st.text_input("Custom Chapter Name:") if chap_pick == "✍️ Custom Chapter..." else chap_pick
            extra_sub = st.multiselect("Extra Revision Subjects:", [s for s in subjects if s != target_sub])
        if st.button("⚔️ Forge Complete Day Timetable", key="btn_tt"):
            if not api_key: st.warning("Add Gemini API key first!")
            else:
                with st.spinner("Crafting your aesthetic schedule..."):
                    raw = ask_gemini(api_key, f"Create an hour-by-hour timetable from {wake_time} to {sleep_time} for a {user_age}yo ({user_gender}) in {user_class} ({exam_prep}, NCERT). School: {school_start}-{school_end}. Main Study: {target_sub} - {final_chapter}. Extra: {extra_sub}. Use a Markdown table (Time | Activity | Category) with workout & 10-min breaks. End with exact text 'SYNC_BLOCKS:' followed by 3-5 study blocks as: Time - Subject: Topic | Minutes")
                    if "SYNC_BLOCKS:" in raw:
                        disp, sync = raw.split("SYNC_BLOCKS:", 1)
                        st.markdown(disp.strip())
                        tasks = [(t.strip(), min(120, max(5, int("".join(c for c in m if c.isdigit()))))) for l in sync.strip().splitlines() if "|" in l for t, m in [l.rsplit("|", 1)] if t.strip() and any(c.isdigit() for c in m)]
                        if tasks: st.session_state.scheduled_tasks = tasks; st.success("✅ Synced! Tap **Deep Focus Domain** above to start.")
                    elif raw: st.markdown(raw)
    with sub_fit:
        fc1, fc2, fc3 = st.columns([1, 1, 1])
        with fc1:
            w_time = st.selectbox("Workout Time:", TIME_SLOTS, index=35)
            w_dur = st.selectbox("Duration:", ["20 Mins", "30 Mins", "45 Mins", "60 Mins"], index=2)
        with fc2:
            w_style = st.selectbox("Training Style:", ["Home Calisthenics (Pushups, Squats, Planks)", "Lean Muscle & Strength", "Morning Yoga & Posture", "Cardio & Stamina", "✍️ Custom..."])
            w_custom = st.text_input("Custom Exercises / Equipment:")
        with fc3: st.markdown(SVG_PHYSIQUE, unsafe_allow_html=True)
        if st.button("🔥 Generate Exact Workout Plan", key="btn_fit"):
            if not api_key: st.warning("Add Gemini API key first!")
            else:
                with st.spinner("Designing training arc..."):
                    res = ask_gemini(api_key, f"Safe step-by-step workout for a {user_age}yo ({user_gender}) at {w_time} for {w_dur}. Style: {w_style}. Custom: {w_custom}. Include Warmup, Exact Exercises (Sets, Reps, Rest), and Cooldown.")
                    if res: st.markdown(res)

elif page == "tab2":
    col_f1, col_f2 = st.columns([1.2, 1])
    with col_f1:
        if st.session_state.scheduled_tasks:
            st.success("🔗 Synced from Your Morning Timetable:")
            labels = [f"{t[0]} ({t[1]} mins)" for t in st.session_state.scheduled_tasks]
            idx = st.selectbox("Select Study Block:", range(len(labels)), format_func=lambda i: labels[i])
            study_task, def_m = st.session_state.scheduled_tasks[idx]
            focus_minutes = st.slider("Minutes:", 5, 120, def_m, 5)
        else:
            st.info("💡 Forge your timetable in **Morning Arc** first to auto-load your study blocks here!")
            study_task = st.selectbox("Quick Mission:", [f"{user_class} {subjects[0]} Revision", "Solve 1 Timed Practice Sheet", "Formula & Rapid Revision"])
            focus_minutes = st.slider("Minutes:", 5, 120, 25, 5)
        if st.button("⚡ Activate Focus Domain", key="btn_fc"):
            st.warning(f"🔒 LOCKED IN: {study_task}. Put your phone away!")
            bar, timer, total = st.progress(0), st.empty(), focus_minutes * 60
            for s in range(total, -1, -1):
                m, sc = divmod(s, 60); timer.metric("⏳ Time Left", f"{m:02d}:{sc:02d}"); bar.progress((total - s) / total); time.sleep(1)
            st.success("🏆 Session Complete! +100 Focus XP."); st.balloons()
    with col_f2:
        st.markdown(SVG_ANIME_DESK, unsafe_allow_html=True)
        st.checkbox("Phone on Silent / in another room"); st.checkbox("Social media tabs closed")

elif page == "tab3":
    st.header(f"📚 Academy Zone — {user_class} (NCERT)")
    c1, c2 = st.columns(2)
    with c1: sc_sub = st.selectbox("Subject:", subjects, key="sc_s")
    with c2:
        sc_pick = st.selectbox("NCERT Chapter:", get_ncert_chapters(api_key, user_class, sc_sub), key="sc_c")
        sc_chap = st.text_input("Custom Chapter:", key="sc_cust") if sc_pick == "✍️ Custom Chapter..." else sc_pick
    if st.button("📖 Unlock NCERT Notes & Quiz", key="btn_sc"):
        if not api_key: st.warning("Add Gemini API key first!")
        else:
            with st.spinner("Preparing NCERT notes & quiz..."):
                res = ask_gemini(api_key, f"NCERT study guide for {user_class} (age {user_age}) {sc_sub} - '{sc_chap}': 1. Simple Summary, 2. Key Terms/Formulas, 3. 5 NCERT MCQs, 4. Answer Key & Explanations.")
                if res: st.markdown(res)

elif page == "tab4":
    col_j1, col_j2 = st.columns([2.2, 1])
    with col_j1:
        sub_f, sub_d = st.tabs(["⚡ Formulas & Short Notes", "📄 Daily Practice Problems (DPP PDF)"])
        def_idx = 1 if exam_prep == "NEET (Medical)" else 0
        with sub_f:
            f1, f2, f3, f4 = st.columns(4)
            with f1: f_exam = st.selectbox("Exam:", ["JEE Main & Adv", "NEET UG"], index=def_idx, key="fe")
            with f2: f_cls = st.selectbox("NCERT Class:", ["Class 11", "Class 12"], key="fc")
            with f3: f_sub = st.selectbox("Subject:", ["Physics", "Chemistry", "Mathematics", "Biology"], key="fs")
            with f4:
                fp = st.selectbox("Chapter:", get_ncert_chapters(api_key, f_cls, f_sub), key="fch")
                f_chap = st.text_input("Custom:", key="fcu") if fp == "✍️ Custom Chapter..." else fp
            if st.button("🚀 Generate Formula Sheet & Short Notes", key="btn_f"):
                if not api_key: st.warning("Add Gemini API key first!")
                else:
                    with st.spinner("Compiling formulas & NCERT short notes..."):
                        fn = ask_gemini(api_key, f"{f_exam} Formula Sheet & NCERT Short Notes for {f_cls} {f_sub} - '{f_chap}': 1. All Formulas & Units, 2. High-Yield NCERT Points, 3. Memory Tricks & Traps. Plain text for PDF.")
                        if fn: st.markdown(fn); st.download_button("📥 Download Formulas PDF", create_pdf(f"{f_exam} Formulas: {f_chap}", fn), f"{f_chap}_Formulas.pdf", "application/pdf")
        with sub_d:
            j1, j2, j3, j4 = st.columns(4)
            with j1: d_exam = st.selectbox("Exam:", ["JEE Main & Adv", "NEET UG"], index=def_idx, key="de")
            with j2: d_cls = st.selectbox("NCERT Class:", ["Class 11", "Class 12"], key="dc")
            with j3: d_sub = st.selectbox("Subject:", ["Physics", "Chemistry", "Mathematics", "Biology"], key="ds")
            with j4:
                dp = st.selectbox("Topic:", get_ncert_chapters(api_key, d_cls, d_sub), key="dch")
                d_chap = st.text_input("Custom:", key="dcu") if dp == "✍️ Custom Chapter..." else dp
            if st.button("🔥 Generate DPP & Answer Key PDF", key="btn_d"):
                if not api_key: st.warning("Add Gemini API key first!")
                else:
                    with st.spinner("Forging DPP sheet..."):
                        dpp = ask_gemini(api_key, f"{d_exam} DPP sheet for {d_cls} {d_sub} - '{d_chap}': 8 exam-level MCQs (Q1-Q8, options A-D) + Answer Key & Solutions. Plain text only for PDF.")
                        if dpp: st.markdown(dpp); st.download_button("📥 Download DPP PDF", create_pdf(f"{d_exam} DPP: {d_chap}", dpp), f"{d_chap}_DPP.pdf", "application/pdf")
    with col_j2:
        st.markdown(SVG_IIT_GATE, unsafe_allow_html=True)
        st.info("🎯 **Strategy:** 1. Revise Formulas -> 2. Solve 1 Timed DPP -> 3. Review Mistakes.")

elif page == "tab5":
    st.header("🌙 Sensei Mentor: Reflection & Mindset Reset")
    st.caption("🛡️ Supportive Study Mentor: If in severe distress, talk to a parent, teacher, or call Tele-MANAS at 14416 (India).")
    mood = st.selectbox("Current Mindset:", ["Guilty about wasting time on phone", "Overwhelmed by syllabus", "Unmotivated / procrastinating", "Struggling to balance study & health"])
    thought = st.text_area("Share what happened:", placeholder="I wasted 2 hours scrolling on my phone and feel terrible...")
    if st.button("🤝 Seek Sensei Guidance", key="btn_mn"):
        if not api_key: st.warning("Add Gemini API key first!")
        elif not thought.strip(): st.warning("Write a few lines first.")
        else:
            with st.spinner("Listening..."):
                sys_p = f"Empathetic anime Sensei mentor for a {user_age}yo ({user_gender}) in {user_class}. Validate emotions without judgment, reveal root cause of distraction, and give one tiny '5-Minute Comeback Quest'. If crisis thoughts appear, share Tele-MANAS helpline 14416."
                res = ask_gemini(api_key, f"Mood: {mood}. Story: {thought}", system_instruction=sys_p)
                if res: st.success("✨ **Sensei's Words:**"); st.markdown(res)
