import streamlit as st
from google import genai
from fpdf import FPDF
import time

st.set_page_config(page_title="SHONEN STUDY ARC | Aesthetic Study Hub", page_icon="📜", layout="wide")

st.markdown("""
<style>
    /* Mobile-First Warm Cream & Editorial Typography */
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1100px; }
    h1, h2, h3 { color: #1C1917 !important; font-family: 'Georgia', serif; letter-spacing: -0.3px; }
    p, label, span, div { color: #1C1917; }
    
    /* Aesthetic Editorial Quote Card */
    .aesthetic-card {
        background: #F4EFE6;
        border-left: 4px solid #D97706;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 18px;
        box-shadow: 0 4px 14px rgba(28, 25, 23, 0.06);
    }
    .quote-text { font-family: 'Georgia', serif; font-size: 1.05rem; font-style: italic; color: #1C1917; }
    .quote-tag { font-size: 0.78rem; font-weight: 700; letter-spacing: 1.2px; color: #B45309; margin-top: 6px; text-transform: uppercase; }

    /* Mobile-Friendly Full-Width Rounded Buttons */
    .stButton>button {
        width: 100%;
        background: #1C1917 !important;
        color: #FDFBF7 !important;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 1.2rem;
        font-weight: 600;
        letter-spacing: 0.4px;
        box-shadow: 0 4px 12px rgba(28, 25, 23, 0.15);
        transition: all 0.2s ease;
    }
    .stButton>button:hover { background: #B45309 !important; color: #FFFFFF !important; transform: translateY(-1px); }

    /* Scrollable Pill Tabs for Mobile Screens */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #F4EFE6;
        padding: 6px;
        border-radius: 12px;
        overflow-x: auto;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 14px;
        font-weight: 600;
        color: #57534E !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FDFBF7 !important;
        color: #1C1917 !important;
        box-shadow: 0 2px 8px rgba(28, 25, 23, 0.08);
    }
</style>
""", unsafe_allow_html=True)

# Warm Aesthetic Minimalist SVG Artworks (Matches Cream & Terracotta Palette)
SVG_PHYSIQUE = '<svg viewBox="0 0 400 165" xmlns="http://w3.org" style="border-radius:14px; border:1px solid #E7E0D2; box-shadow:0 4px 12px rgba(0,0,0,0.05);"><rect width="400" height="165" fill="#F4EFE6"/><circle cx="200" cy="66" r="42" fill="none" stroke="#D97706" stroke-width="2.5" stroke-dasharray="6 4"/><circle cx="200" cy="48" r="9" fill="#1C1917"/><path d="M176 63 L224 63 L214 104 L186 104 Z" fill="#D97706"/><text x="200" y="134" font-family="Georgia, serif" font-size="14" font-weight="bold" fill="#1C1917" text-anchor="middle">Aesthetic Physique &amp; Vitality</text><text x="200" y="151" font-family="sans-serif" font-size="10" fill="#78716C" text-anchor="middle">DISCIPLINED BODY • CALM &amp; SHARP MIND</text></svg>'
SVG_ANIME_DESK = '<svg viewBox="0 0 400 165" xmlns="http://w3.org" style="border-radius:14px; border:1px solid #E7E0D2; box-shadow:0 4px 12px rgba(0,0,0,0.05);"><rect width="400" height="165" fill="#F4EFE6"/><circle cx="315" cy="42" r="22" fill="#FDE68A"/><rect x="65" y="122" width="270" height="8" rx="4" fill="#A8A29E"/><rect x="140" y="102" width="55" height="20" rx="3" fill="#FDFBF7" stroke="#1C1917" stroke-width="2"/><path d="M115 122 L115 68 L142 56" fill="none" stroke="#D97706" stroke-width="3.5" stroke-linecap="round"/><text x="200" y="150" font-family="Georgia, serif" font-size="13" font-weight="bold" fill="#1C1917" text-anchor="middle">Quiet Study Sanctuary • Deep Focus</text></svg>'
SVG_IIT_GATE = '<svg viewBox="0 0 400 165" xmlns="http://w3.org" style="border-radius:14px; border:1px solid #E7E0D2; box-shadow:0 4px 12px rgba(0,0,0,0.05);"><rect width="400" height="165" fill="#F4EFE6"/><path d="M155 64 Q200 28 245 64 Z" fill="#D97706"/><rect x="115" y="64" width="170" height="54" rx="4" fill="#FDFBF7" stroke="#1C1917" stroke-width="2"/><rect x="188" y="88" width="24" height="30" fill="#D97706"/><text x="200" y="140" font-family="Georgia, serif" font-size="14" font-weight="bold" fill="#1C1917" text-anchor="middle">Dream Campus: IIT &amp; AIIMS</text><text x="200" y="156" font-family="sans-serif" font-size="10" fill="#78716C" text-anchor="middle">ONE CONSISTENT DPP EVERY SINGLE DAY</text></svg>'

TIME_SLOTS = [f"{12 if h % 12 == 0 else h % 12}:{m:02d} {'AM' if h < 12 else 'PM'}" for h in range(24) for m in (0, 30)]
if "scheduled_tasks" not in st.session_state: st.session_state.scheduled_tasks = []
if "ncert_cache" not in st.session_state: st.session_state.ncert_cache = {}
if "ai_uses" not in st.session_state: st.session_state.ai_uses = 0
if "is_pro" not in st.session_state: st.session_state.is_pro = False
from datetime import date

@st.cache_resource
def get_global_tracker():
    return {"day": str(date.today()), "total_calls": 0}

tracker = get_global_tracker()
if tracker["day"] != str(date.today()):
    tracker["day"] = str(date.today())
    tracker["total_calls"] = 0

FREE_LIMIT = 3          # Max 3 free uses per friend's session
GLOBAL_DAILY_MAX = 60   # Hard server cap per day so your free API quota NEVER runs out

FREE_LIMIT = 5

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
            st.warning("🌙 Daily community energy limit reached! Come back tomorrow or enter an **S-Rank Pro Code** in the sidebar.")
            return ""
        if st.session_state.ai_uses >= FREE_LIMIT:
            st.warning(f"⚡ Free preview limit reached ({FREE_LIMIT}/{FREE_LIMIT} uses). Enter an **S-Rank Pro Code** in the sidebar (`>`) for unlimited access!")
            return ""
    client = genai.Client(api_key=api_key.strip())
    config = {"system_instruction": system_instruction} if system_instruction else None
    last_err = ""
    for m_name in ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.5-flash-lite"]:
        try:
            reply = client.models.generate_content(model=m_name, contents=prompt, config=config).text
            if count_usage:
                st.session_state.ai_uses += 1
                tracker["total_calls"] += 1
            return reply
        except Exception as e:
            last_err = str(e)
            continue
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
    else:
        api_key = st.text_input("🔑 Gemini API Key:", type="password")
    st.divider()
    if st.session_state.is_pro:
        st.success("👑 **S-RANK PRO UNLOCKED**")
    else:
        rem = max(0, FREE_LIMIT - st.session_state.ai_uses)
        st.info(f"⚡ **Free Uses Left:** {rem} / {FREE_LIMIT}")
        code_in = st.text_input("🎟️ S-Rank Pro Code:", type="password")
        if code_in:
            if code_in.strip() == st.secrets.get("PRO_CODE", "SRANK2027"):
                st.session_state.is_pro = True; st.rerun()
            else: st.error("Invalid Code")
    st.divider()
    st.progress(0.85, text="XP to Next Rank: 85%")
    st.markdown("**Rank:** S-Rank Scholar • **Streak:** 🔥 7 Days")

st.title("📜 Shonen Study Arc")
st.markdown('<div class="aesthetic-card"><div class="quote-text">"Discipline is choosing between what you want now and what you want most. Build your quiet focus."</div><div class="quote-tag">Aesthetic Digital School • NCERT &amp; JEE/NEET • Mind &amp; Body</div></div>', unsafe_allow_html=True)

with st.expander("👤 Student Profile Setup (Age, Gender, Class & Exam Target)", expanded=True):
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

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🌅 Morning Arc", "🔒 Deep Focus", "📚 Academy (1-12)", "🏛️ JEE & NEET", "🌙 Sensei"])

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
            study_task = st.selectbox("Quick Mission:", [f"{user_class} {subjects[0]} Revision", "Solve 1 Timed Practice Sheet", "Formula & Rapid Revision"])

        if st.button("⚡ Activate Focus Domain", key="btn_fc"):
            st.warning(f"🔒 LOCKED IN: {study_task}. Put your phone away!")
            bar, timer, total = st.progress(0), st.empty(), focus_minutes * 60
            for s in range(total, -1, -1):
                m, sc = divmod(s, 60); timer.metric("⏳ Time Left", f"{m:02d}:{sc:02d}"); bar.progress((total - s) / total); time.sleep(1)
            st.success("🏆 Session Complete! +100 Focus XP."); st.balloons()
    with col_f2:
        st.markdown(SVG_ANIME_DESK, unsafe_allow_html=True)
        st.checkbox("Phone on Silent / in another room"); st.checkbox("Social media tabs closed")

with tab3:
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

with tab5:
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
