import streamlit as st
from google import genai
from fpdf import FPDF
from datetime import date
import time

st.set_page_config(page_title="SHONEN STUDY ARC | Preetam Pawar", page_icon="📜", layout="wide")

st.markdown("""
<style>
    .block-container { padding-top: 0.6rem !important; padding-bottom: 1rem !important; max-width: 850px; }
    header[data-testid="stHeader"] { height: 2rem; background: transparent; }
    h1, h2, h3 { color: #1C1917 !important; font-family: 'Georgia', serif; }
    p, label, span, div { color: #1C1917; }

    /* Screen 2: Square Hub Tiles (Zero Scroll Grid) */
    .stButton>button { width: 100%; min-height: 82px; background: #F4EFE6 !important; color: #1C1917 !important; border: 1.5px solid #D6CBB8 !important; border-radius: 16px !important; padding: 10px 8px !important; font-weight: 700 !important; font-size: 0.92rem !important; line-height: 1.3 !important; box-shadow: 0 4px 10px rgba(28, 25, 23, 0.05); }
    .stButton>button:hover { background: #1C1917 !important; color: #FDFBF7 !important; border-color: #1C1917 !important; }
    @media (max-width: 768px) {
        div[data-testid="stHorizontalBlock"] { display: grid !important; grid-template-columns: repeat(2, 1fr) !important; gap: 10px !important; }
        div[data-testid="column"] { width: 100% !important; min-width: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

SVG_SPLASH_ART = '<svg viewBox="0 0 420 190" xmlns="http://w3.org" style="max-width:340px; width:100%; margin:16px auto 0; display:block; border-radius:16px; border:1px solid #292524; background:#12131A;"><defs><radialGradient id="sunrise" cx="50%" cy="68%" r="55%"><stop offset="0%" stop-color="#F59E0B" stop-opacity="0.45"/><stop offset="100%" stop-color="#12131A" stop-opacity="0"/></radialGradient></defs><rect width="420" height="190" fill="#12131A"/><circle cx="210" cy="115" r="95" fill="url(#sunrise)"/><circle cx="65" cy="35" r="1.5" fill="#FDE68A"/><circle cx="345" cy="42" r="2" fill="#FDE68A"/><circle cx="120" cy="52" r="1.2" fill="#FFFFFF"/><circle cx="295" cy="28" r="1.5" fill="#FFFFFF"/><circle cx="210" cy="112" r="34" fill="#F59E0B"/><polygon points="40,190 210,78 380,190" fill="#1C1917"/><polygon points="210,78 182,115 202,108 210,120 222,106 238,115" fill="#F59E0B" opacity="0.85"/><circle cx="210" cy="62" r="4.5" fill="#FFFFFF"/><path d="M210 67 L210 78 M204 71 L216 68" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round"/><text x="210" y="164" font-family="Georgia, serif" font-size="11.5" font-weight="bold" fill="#FFFFFF" text-anchor="middle" letter-spacing="0.8">"RISE ABOVE DISTRACTIONS • OWN YOUR FUTURE"</text><text x="210" y="180" font-family="sans-serif" font-size="9.5" fill="#FBBF24" text-anchor="middle" letter-spacing="1.5">FOCUS • DISCIPLINE • EXCELLENCE</text></svg>'

<svg viewBox="0 0 420 190" xmlns="http://w3.org" style="max-width:340px; width:100%; margin:14px auto; display:block; border-radius:16px; border:1px solid #292524; background:#12131A;">
  <defs>
    <radialGradient id="sunrise" cx="50%" cy="68%" r="55%">
      <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#12131A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="peak" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#292524"/><stop offset="100%" stop-color="#090A0F"/>
    </linearGradient>
  </defs>
  <rect width="420" height="190" fill="#12131A"/>
  <circle cx="210" cy="115" r="95" fill="url(#sunrise)"/>
  <!-- Stars -->
  <circle cx="65" cy="35" r="1.5" fill="#FDE68A"/><circle cx="345" cy="42" r="2" fill="#FDE68A"/>
  <circle cx="120" cy="52" r="1.2" fill="#FFFFFF"/><circle cx="295" cy="28" r="1.5" fill="#FFFFFF"/>
  <!-- Rising Sun -->
  <circle cx="210" cy="112" r="34" fill="#F59E0B"/>
  <!-- Mountain Summit -->
  <polygon points="40,190 210,78 380,190" fill="url(#peak)"/>
  <polygon points="210,78 182,115 202,108 210,120 222,106 238,115" fill="#F59E0B" opacity="0.85"/>
  <!-- Climber / Student Silhouette at Summit -->
  <circle cx="210" cy="62" r="4.5" fill="#FFFFFF"/>
  <path d="M210 67 L210 78 M204 71 L216 68" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round"/>
  <text x="210" y="164" font-family="Georgia, serif" font-size="12" font-weight="bold" fill="#FFFFFF" text-anchor="middle" letter-spacing="1">"RISE ABOVE DISTRACTIONS • OWN YOUR FUTURE"</text>
  <text x="210" y="180" font-family="sans-serif" font-size="9.5" fill="#FBBF24" text-anchor="middle" letter-spacing="1.5">FOCUS • DISCIPLINE • EXCELLENCE</text>
</svg>
'''

SVG_PHYSIQUE = '<svg viewBox="0 0 400 155" xmlns="http://w3.org" style="border-radius:14px; border:1px solid #E7E0D2;"><rect width="400" height="155" fill="#F4EFE6"/><circle cx="200" cy="60" r="38" fill="none" stroke="#D97706" stroke-width="2.5" stroke-dasharray="6 4"/><circle cx="200" cy="44" r="9" fill="#1C1917"/><path d="M176 58 L224 58 L214 98 L186 98 Z" fill="#D97706"/><text x="200" y="128" font-family="Georgia, serif" font-size="13" font-weight="bold" fill="#1C1917" text-anchor="middle">Aesthetic Physique &amp; Vitality</text><text x="200" y="145" font-family="sans-serif" font-size="10" fill="#78716C" text-anchor="middle">DISCIPLINED BODY • SHARP MIND</text></svg>'
SVG_ANIME_DESK = '<svg viewBox="0 0 400 155" xmlns="http://w3.org" style="border-radius:14px; border:1px solid #E7E0D2;"><rect width="400" height="155" fill="#F4EFE6"/><circle cx="315" cy="38" r="18" fill="#FDE68A"/><rect x="65" y="116" width="270" height="8" rx="4" fill="#A8A29E"/><rect x="140" y="96" width="55" height="20" rx="3" fill="#FDFBF7" stroke="#1C1917" stroke-width="2"/><path d="M115 116 L115 64 L142 52" fill="none" stroke="#D97706" stroke-width="3.5"/><text x="200" y="144" font-family="Georgia, serif" font-size="13" font-weight="bold" fill="#1C1917" text-anchor="middle">Quiet Study Sanctuary • Deep Focus</text></svg>'
SVG_IIT_GATE = '<svg viewBox="0 0 400 155" xmlns="http://w3.org" style="border-radius:14px; border:1px solid #E7E0D2;"><rect width="400" height="155" fill="#F4EFE6"/><path d="M155 60 Q200 24 245 60 Z" fill="#D97706"/><rect x="115" y="60" width="170" height="50" rx="4" fill="#FDFBF7" stroke="#1C1917" stroke-width="2"/><rect x="188" y="82" width="24" height="28" fill="#D97706"/><text x="200" y="134" font-family="Georgia, serif" font-size="13" font-weight="bold" fill="#1C1917" text-anchor="middle">Dream Campus: IIT &amp; AIIMS</text><text x="200" y="149" font-family="sans-serif" font-size="10" fill="#78716C" text-anchor="middle">ONE CONSISTENT DPP EVERY SINGLE DAY</text></svg>'

TIME_SLOTS = [f"{12 if h % 12 == 0 else h % 12}:{m:02d} {'AM' if h < 12 else 'PM'}" for h in range(24) for m in (0, 30)]
for k, v in [("scheduled_tasks", []), ("ncert_cache", {}), ("ai_uses", 0), ("is_pro", False), ("screen", "splash")]:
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
            st.warning("🌙 Daily limit reached! Enter an **S-Rank Pro Code** in the sidebar (`>`).")
            return ""
        if st.session_state.ai_uses >= FREE_LIMIT:
            st.warning(f"⚡ Free limit reached ({FREE_LIMIT}/{FREE_LIMIT} uses). Enter an **S-Rank Pro Code** in the sidebar (`>`)!")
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

scr = st.session_state.screen

# ==============================================================================
# SCREEN 1: FULL-BLACK GAME SPLASH SCREEN WITH WHITE FONT & MOTIVATIONAL ART
# ==============================================================================
if scr == "splash":
    st.markdown(f"""
    <style>
        .stApp, [data-testid="stAppViewContainer"] {{ background-color: #090A0F !important; }}
        .black-splash {{
            background: linear-gradient(160deg, #090A0F 0%, #14161F 100%);
            border: 1.5px solid #292524;
            border-radius: 24px;
            padding: 32px 20px;
            text-align: center;
            margin-top: 4vh;
            box-shadow: 0 16px 40px rgba(0, 0, 0, 0.75);
        }}
        .bs-tag {{ font-size: 0.75rem; font-weight: 700; letter-spacing: 2.5px; color: #F59E0B !important; text-transform: uppercase; margin-bottom: 8px; }}
        .bs-title {{ font-family: 'Georgia', serif; font-size: 2.2rem; font-weight: 900; color: #FFFFFF !important; line-height: 1.15; margin: 0; text-shadow: 0 0 20px rgba(245, 158, 11, 0.25); }}
        .bs-creator {{ font-size: 0.95rem; font-weight: 500; color: #E7E5E4 !important; margin-top: 12px; letter-spacing: 1px; }}
        .bs-creator span {{ color: #FFFFFF !important; font-weight: 800; border-bottom: 2px solid #F59E0B; padding-bottom: 2px; }}
    </style>
    <div class="black-splash">
        <div class="bs-tag">AI Study &amp; Discipline System</div>
        <div class="bs-title">📜 SHONEN<br>STUDY ARC</div>
        <div class="bs-creator">Created by <span>Preetam Pawar</span></div>
        {SVG_SPLASH_ART}
    </div>
    """, unsafe_allow_html=True)
    time.sleep(5.5)
    st.session_state.screen = "hub"
    st.rerun()



elif scr == "hub":
    st.markdown("### 📜 Shonen Study Arc")
    with st.expander("👤 My Profile (Age, Class & Exam)", expanded=False):
        p1, p2, p3, p4 = st.columns(4)
        with p1: st.session_state.u_age = st.number_input("Age:", 5, 25, st.session_state.get("u_age", 16))
        with p2: st.session_state.u_gen = st.selectbox("Gender:", ["Male", "Female", "Prefer not to say"])
        with p3: st.session_state.u_cls = st.selectbox("Class (NCERT):", [f"Class {i}" for i in range(1, 13)], index=10)
        with p4: st.session_state.u_exm = st.selectbox("Exam:", ["None (School)", "JEE", "NEET"])

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🌅\nTimetable & Workout", key="go_1"): st.session_state.screen = "tab1"; st.rerun()
        if st.button("📚\nAcademy (1–12)", key="go_3"): st.session_state.screen = "tab3"; st.rerun()
        if st.button("🌙\nSensei Mentor", key="go_5"): st.session_state.screen = "tab5"; st.rerun()
    with c2:
        if st.button("🔒\nDeep Focus Timer", key="go_2"): st.session_state.screen = "tab2"; st.rerun()
        if st.button("🏛️\nJEE & NEET Arena", key="go_4"): st.session_state.screen = "tab4"; st.rerun()
        if st.button("🏠\nTitle Screen", key="go_0"): st.session_state.screen = "splash"; st.rerun()

else:
    user_age = st.session_state.get("u_age", 16)
    user_gender = st.session_state.get("u_gen", "Male")
    user_class = st.session_state.get("u_cls", "Class 11")
    exam_prep = st.session_state.get("u_exm", "None (School)")
    c_num = int(user_class.split()[1])
    if c_num <= 5: subjects = ["Mathematics", "EVS / The World Around Us", "English", "Hindi"]
    elif c_num <= 10: subjects = ["Science", "Mathematics", "Social Science", "English", "Computer Science"]
    elif exam_prep == "JEE": subjects = ["Physics", "Chemistry", "Mathematics", "English", "Computer Science"]
    elif exam_prep == "NEET": subjects = ["Physics", "Chemistry", "Biology", "English"]
    else: subjects = ["Physics", "Chemistry", "Mathematics", "Biology", "English", "Computer Science", "Economics", "History"]

    if st.button("← Back to 5-Square Hub", key="back_hub"):
        st.session_state.screen = "hub"; st.rerun()

    if scr == "tab1":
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
                            if tasks: st.session_state.scheduled_tasks = tasks; st.success("✅ Synced! Go back and tap **Deep Focus Timer**.")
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

    elif scr == "tab2":
        col_f1, col_f2 = st.columns([1.2, 1])
        with col_f1:
            if st.session_state.scheduled_tasks:
                st.success("🔗 Synced from Your Morning Timetable:")
                labels = [f"{t[0]} ({t[1]} mins)" for t in st.session_state.scheduled_tasks]
                idx = st.selectbox("Select Study Block:", range(len(labels)), format_func=lambda i: labels[i])
                study_task, def_m = st.session_state.scheduled_tasks[idx]
                focus_minutes = st.slider("Minutes:", 5, 120, def_m, 5)
            else:
                st.info("💡 Forge your timetable in **Timetable & Workout** first to auto-load your study blocks here!")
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

    elif scr == "tab3":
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

    elif scr == "tab4":
        col_j1, col_j2 = st.columns([2.2, 1])
        with col_j1:
            sub_f, sub_d = st.tabs(["⚡ Formulas & Short Notes", "📄 Daily Practice Problems (DPP PDF)"])
            def_idx = 1 if exam_prep == "NEET" else 0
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

    elif scr == "tab5":
        st.header("🌙 Sensei Mentor: Reflection & Mindset Reset")
        st.caption("🛡️ Supportive Study Mentor: If in severe distress, talk to a parent, teacher, or call Tele-MANAS at 14416 (India).")
        mood = st.selectbox("Current Mindset:", ["Guilty about wasting time on phone", "Overwhelmed by syllabus", "Unmotivated / procrastinating", "Struggling to balance study & health"])
        thought = st.text_area("Share what happened:", placeholder="I wasted 2 hours scrolling on my phone and feel terrible...")
