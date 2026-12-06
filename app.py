import streamlit as st
from google import genai
from fpdf import FPDF
import time

st.set_page_config(page_title="SHONEN STUDY ARC | AI Digital School", page_icon="⚡", layout="wide")

SVG_PHYSIQUE = '<svg viewBox="0 0 400 160" xmlns="http://w3.org" style="border-radius:10px; border:1px solid #ff2a85;"><rect width="400" height="160" fill="#141e30"/><circle cx="200" cy="65" r="40" fill="none" stroke="#00f2fe" stroke-width="3" stroke-dasharray="6 4"/><circle cx="200" cy="48" r="9" fill="#00f2fe"/><path d="M178 62 L222 62 L213 102 L187 102 Z" fill="#ff2a85"/><text x="200" y="132" font-family="sans-serif" font-size="13" font-weight="bold" fill="#fff" text-anchor="middle">AESTHETIC PHYSIQUE ARC</text><text x="200" y="148" font-family="sans-serif" font-size="10" fill="#00f2fe" text-anchor="middle">STRONG BODY • SHARP MIND</text></svg>'
SVG_ANIME_DESK = '<svg viewBox="0 0 400 160" xmlns="http://w3.org" style="border-radius:10px; border:1px solid #00f2fe;"><rect width="400" height="160" fill="#090d16"/><circle cx="320" cy="34" r="16" fill="#fef08a"/><rect x="60" y="120" width="280" height="7" fill="#334155"/><rect x="135" y="102" width="55" height="18" fill="#0f172a" stroke="#00f2fe" stroke-width="2"/><text x="200" y="146" font-family="sans-serif" font-size="12" font-weight="bold" fill="#00f2fe" text-anchor="middle">MIDNIGHT FOCUS DOMAIN • LOCKED IN</text></svg>'
SVG_IIT_GATE = '<svg viewBox="0 0 400 160" xmlns="http://w3.org" style="border-radius:10px; border:1px solid #00f2fe;"><rect width="400" height="160" fill="#0f172a"/><path d="M155 62 Q200 26 245 62 Z" fill="#ff2a85"/><rect x="115" y="62" width="170" height="52" fill="#1e293b" stroke="#00f2fe" stroke-width="2"/><text x="200" y="136" font-family="sans-serif" font-size="13" font-weight="bold" fill="#fff" text-anchor="middle">DREAM DESTINATION: IIT / AIIMS</text><text x="200" y="151" font-family="sans-serif" font-size="10" fill="#00f2fe" text-anchor="middle">SOLVE 1 DPP EVERY SINGLE DAY</text></svg>'

TIME_SLOTS = [f"{12 if h % 12 == 0 else h % 12}:{m:02d} {'AM' if h < 12 else 'PM'}" for h in range(24) for m in (0, 30)]
if "scheduled_tasks" not in st.session_state: st.session_state.scheduled_tasks = []
if "ncert_cache" not in st.session_state: st.session_state.ncert_cache = {}

def create_pdf(title, content):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, title, ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 7, content.encode("latin-1", "replace").decode("latin-1"))
    return bytes(pdf.output())

def ask_gemini(api_key, prompt, system_instruction=None):
    client = genai.Client(api_key=api_key.strip())
    config = {"system_instruction": system_instruction} if system_instruction else None
    last_err = ""
    for m_name in ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.5-flash-lite"]:
        try:
            return client.models.generate_content(model=m_name, contents=prompt, config=config).text
        except Exception as e:
            last_err = str(e)
            continue
    st.error(f"⚠️ API Message: {last_err}")
    return ""

def get_ncert_chapters(api_key, cls, sub):
    cache_key = f"{cls}_{sub}"
    if cache_key in st.session_state.ncert_cache:
        return st.session_state.ncert_cache[cache_key]
    if not api_key:
        return ["✍️ Custom Chapter..."]
    res = ask_gemini(api_key, f"List ONLY the official NCERT textbook chapter names for {cls} {sub} in India, one per line, no numbers or bullets.")
    if not res:
        return ["✍️ Custom Chapter..."]
    chaps = [line.strip("-•1234567890. ") for line in res.splitlines() if line.strip()] + ["✍️ Custom Chapter..."]
    st.session_state.ncert_cache[cache_key] = chaps
    return chaps

    return [line.strip("-•1234567890. ") for line in res.splitlines() if line.strip()] + ["✍️ Custom Chapter..."]


with st.sidebar:
    st.title("⚡ MAIN CHARACTER HUD")
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("🟢 AI Core Connected")
    else:
        api_key = st.text_input("🔑 Gemini API Key:", type="password")


    st.divider()
    st.progress(0.85, text="XP to Next Rank: 85%")
    st.markdown("**Rank:** S-Rank Aspirant | **Streak:** 🔥 7 Days")

st.title("⚡ SHONEN STUDY ARC: AI Digital School")

with st.expander("👤 Student Profile Setup (Age, Gender, Class & Exam Target)", expanded=True):
    p1, p2, p3, p4 = st.columns(4)
    with p1: user_age = st.number_input("Age:", 5, 25, 16)
    with p2: user_gender = st.selectbox("Gender:", ["Male", "Female", "Prefer not to say"])
    with p3: user_class = st.selectbox("Current Class (NCERT):", [f"Class {i}" for i in range(1, 13)], index=10)
    with p4: exam_prep = st.selectbox("Competitive Prep (Optional):", ["None (School Focus)", "JEE (Engineering)", "NEET (Medical)"])
    c_num = int(user_class.split()[1])
    if c_num <= 5: subjects = ["Mathematics", "EVS / The World Around Us", "English", "Hindi"]
    elif c_num <= 10: subjects = ["Science", "Mathematics", "Social Science", "English", "Computer Science"]
    elif exam_prep == "JEE (Engineering)": subjects = ["Physics", "Chemistry", "Mathematics", "English", "Computer Science"]
    elif exam_prep == "NEET (Medical)": subjects = ["Physics", "Chemistry", "Biology", "English"]
    else: subjects = ["Physics", "Chemistry", "Mathematics", "Biology", "English", "Computer Science", "Economics", "History"]

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🌅 Morning Arc & Physique", "🔒 Deep Focus Domain", "📚 Academy Zone (1-12)", "🏛️ IIT-JEE & NEET Arena", "🌙 Sensei Mentor"])
with tab1:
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
            if not api_key: st.warning("Open sidebar ('>' top-left) and paste your Gemini API key!")
            else:
                with st.spinner("Forging NCERT schedule & syncing to Focus Domain..."):
                    raw = ask_gemini(api_key, f"Create an hour-by-hour timetable from {wake_time} to {sleep_time} for a {user_age}yo ({user_gender}) in {user_class} ({exam_prep}, NCERT). School: {school_start}-{school_end}. Main Study: {target_sub} - {final_chapter}. Extra: {extra_sub}. Use a Markdown table (Time | Activity | Category) with workout & 10-min breaks. End with exact text 'SYNC_BLOCKS:' followed by 3-5 study blocks as: Time - Subject: Topic | Minutes")
                    if "SYNC_BLOCKS:" in raw:
                        disp, sync = raw.split("SYNC_BLOCKS:", 1)
                        st.markdown(disp.strip())
                        tasks = [(t.strip(), min(120, max(5, int("".join(c for c in m if c.isdigit()))))) for l in sync.strip().splitlines() if "|" in l for t, m in [l.rsplit("|", 1)] if t.strip() and any(c.isdigit() for c in m)]
                        if tasks: st.session_state.scheduled_tasks = tasks; st.success("✅ Synced to Tab 2 (Deep Focus Domain)!")
                    else: st.markdown(raw)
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
            if not api_key: st.warning("Enter Gemini API key in sidebar!")
            else:
                with st.spinner("Designing training arc..."):
                    st.markdown(ask_gemini(api_key, f"Safe step-by-step workout for a {user_age}yo ({user_gender}) at {w_time} for {w_dur}. Style: {w_style}. Custom: {w_custom}. Include Warmup, Exact Exercises (Sets, Reps, Rest), and Cooldown."))
with tab2:
    col_f1, col_f2 = st.columns([1.2, 1])
    with col_f1:
        if st.session_state.scheduled_tasks:
            st.success("🔗 Synced from Your Morning Timetable:")
            labels = [f"{t[0]} ({t[1]} mins)" for t in st.session_state.scheduled_tasks]
            idx = st.selectbox("Select Study Block:", range(len(labels)), format_func=lambda i: labels[i])
            study_task, def_m = st.session_state.scheduled_tasks[idx]
            focus_minutes = st.slider("Minutes:", 5, 120, def_m, 5)
        else:
            st.info("💡 Forge your timetable in Tab 1 first to auto-load your study blocks here!")
            study_task = st.selectbox("Quick Mission:", [f"{target_sub}: {final_chapter}", "Solve 1 Timed Practice Sheet", "Formula & Rapid Revision"])
            focus_minutes = st.slider("Minutes:", 5, 120, 25, 5)
        if st.button("⚡ Activate Focus Domain", key="btn_fc"):
            st.error(f"🔒 LOCKED IN: {study_task}. Do NOT touch your phone!")
            bar, timer, total = st.progress(0), st.empty(), focus_minutes * 60
            for s in range(total, -1, -1):
                m, sc = divmod(s, 60); timer.metric("⏳ Time Left", f"{m:02d}:{sc:02d}"); bar.progress((total - s) / total); time.sleep(1)
            st.success("🏆 Domain Cleared! +100 Focus XP."); st.balloons()
    with col_f2:
        st.markdown(SVG_ANIME_DESK, unsafe_allow_html=True)
        st.checkbox("Phone in another room"); st.checkbox("Social media tabs closed")
with tab3:
    st.header(f"📚 Academy Zone — {user_class} (NCERT)")
    c1, c2 = st.columns(2)
    with c1: sc_sub = st.selectbox("Subject:", subjects, key="sc_s")
    with c2:
        sc_pick = st.selectbox("NCERT Chapter:", get_ncert_chapters(api_key, user_class, sc_sub), key="sc_c")
        sc_chap = st.text_input("Custom Chapter:", key="sc_cust") if sc_pick == "✍️ Custom Chapter..." else sc_pick
    if st.button("📖 Unlock NCERT Notes & Quiz", key="btn_sc"):
        if not api_key: st.warning("Enter Gemini API key in sidebar!")
        else:
            with st.spinner("Loading NCERT mission..."):
                st.markdown(ask_gemini(api_key, f"NCERT study guide for {user_class} (age {user_age}) {sc_sub} - '{sc_chap}': 1. Simple Summary, 2. Key Terms/Formulas, 3. 5 NCERT MCQs, 4. Answer Key & Explanations."))
with tab4:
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
                if not api_key: st.warning("Enter Gemini API key in sidebar!")
                else:
                    with st.spinner("Compiling formulas & NCERT short notes..."):
                        fn = ask_gemini(api_key, f"{f_exam} Formula Sheet & NCERT Short Notes for {f_cls} {f_sub} - '{f_chap}': 1. All Formulas & Units, 2. High-Yield NCERT Points, 3. Memory Tricks & Traps. Plain text for PDF.")
                        st.markdown(fn); st.download_button("📥 Download Formulas PDF", create_pdf(f"{f_exam} Formulas: {f_chap}", fn), f"{f_chap}_Formulas.pdf", "application/pdf")
        with sub_d:
            j1, j2, j3, j4 = st.columns(4)
            with j1: d_exam = st.selectbox("Exam:", ["JEE Main & Adv", "NEET UG"], index=def_idx, key="de")
            with j2: d_cls = st.selectbox("NCERT Class:", ["Class 11", "Class 12"], key="dc")
            with j3: d_sub = st.selectbox("Subject:", ["Physics", "Chemistry", "Mathematics", "Biology"], key="ds")
            with j4:
                dp = st.selectbox("Topic:", get_ncert_chapters(api_key, d_cls, d_sub), key="dch")
                d_chap = st.text_input("Custom:", key="dcu") if dp == "✍️ Custom Chapter..." else dp
            if st.button("🔥 Generate DPP & Answer Key PDF", key="btn_d"):
                if not api_key: st.warning("Enter Gemini API key in sidebar!")
                else:
                    with st.spinner("Forging DPP sheet..."):
                        dpp = ask_gemini(api_key, f"{d_exam} DPP sheet for {d_cls} {d_sub} - '{d_chap}': 8 exam-level MCQs (Q1-Q8, options A-D) + Answer Key & Solutions. Plain text only for PDF.")
                        st.markdown(dpp); st.download_button("📥 Download DPP PDF", create_pdf(f"{d_exam} DPP: {d_chap}", dpp), f"{d_chap}_DPP.pdf", "application/pdf")
    with col_j2:
        st.markdown(SVG_IIT_GATE, unsafe_allow_html=True)
        st.success("🎯 **Strategy:** 1. Revise Formulas -> 2. Solve 1 Timed DPP -> 3. Review Mistakes.")
with tab5:
    st.header("🌙 Sensei Mentor: Reflection & Mindset Reset")
    st.caption("🛡️ Supportive Study Mentor: If in severe distress, talk to a parent, teacher, or call Tele-MANAS at 14416 (India).")
    mood = st.selectbox("Current Mindset:", ["Guilty about wasting time on phone", "Overwhelmed by syllabus", "Unmotivated / procrastinating", "Struggling to balance study & health"])
    thought = st.text_area("Share what happened:", placeholder="I wasted 2 hours scrolling on my phone and feel terrible...")
    if st.button("🤝 Seek Sensei Guidance", key="btn_mn"):
        if not api_key: st.warning("Enter Gemini API key in sidebar!")
        elif not thought.strip(): st.warning("Write a few lines first.")
        else:
            with st.spinner("Listening..."):
                sys_p = f"Empathetic anime Sensei mentor for a {user_age}yo ({user_gender}) in {user_class}. Validate emotions without judgment, reveal root cause of distraction, and give one tiny '5-Minute Comeback Quest'. If crisis thoughts appear, share Tele-MANAS helpline 14416."
                st.success("✨ **Sensei's Words:**"); st.markdown(ask_gemini(api_key, f"Mood: {mood}. Story: {thought}", system_instruction=sys_p))
