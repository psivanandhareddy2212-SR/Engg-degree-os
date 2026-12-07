import html
import json
import logging
import math
import numbers
import re
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st
from google import genai
from supabase import create_client

logger = logging.getLogger(__name__)
st.set_page_config(page_title="SR EduSphere", page_icon="🎓", layout="wide")
# ═════════════════════════ THEME: 'Aurora Glass' ═════════════════════════
ACCENTS = {
    "violet": "#8b7bff", "cyan": "#22d3ee", "pink": "#ff6fb5",
    "amber": "#fbbf24", "green": "#34d399", "red": "#fb7185",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
h1, h2, h3, h4 { font-family: 'Poppins', sans-serif !important; letter-spacing: -0.01em; }

.stApp {
  background:
    radial-gradient(900px 500px at 8% -5%, rgba(139,123,255,.28), transparent 60%),
    radial-gradient(800px 500px at 100% 0%, rgba(34,211,238,.18), transparent 60%),
    radial-gradient(700px 600px at 50% 110%, rgba(255,111,181,.15), transparent 60%),
    #0b1020;
  color: #e8ecf7;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.6rem; max-width: 1250px; }

section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #12183a 0%, #0d1128 100%);
  border-right: 1px solid rgba(255,255,255,.07);
}
section[data-testid="stSidebar"] .stRadio label {
  padding: .45rem .7rem; border-radius: 12px; transition: all .2s;
}
section[data-testid="stSidebar"] .stRadio label:hover { background: rgba(139,123,255,.15); }

/* hero */
.hero {
  position: relative; overflow: hidden; border-radius: 26px; padding: 28px 32px;
  margin-bottom: 22px; border: 1px solid rgba(255,255,255,.12);
  background: linear-gradient(120deg, rgba(139,123,255,.35), rgba(34,211,238,.18) 60%, rgba(255,111,181,.22));
  box-shadow: 0 20px 60px rgba(0,0,0,.35);
}
.hero::after {
  content: attr(data-icon); position: absolute; right: 26px; top: 50%;
  transform: translateY(-50%) rotate(-8deg); font-size: 96px; opacity: .22;
}
.hero h1 { margin: 0; font-size: 2rem; font-weight: 700; }
.hero p { margin: 6px 0 0; color: #c9d1ee; font-size: 1rem; max-width: 70%; }
.hero .tag {
  display: inline-block; font-size: .72rem; letter-spacing: .12em; text-transform: uppercase;
  padding: 3px 10px; border-radius: 99px; background: rgba(255,255,255,.14); margin-bottom: 10px;
}

/* glass cards */
.glass {
  background: rgba(255,255,255,.055); backdrop-filter: blur(14px);
  border: 1px solid rgba(255,255,255,.10); border-radius: 20px; padding: 18px 20px;
  box-shadow: 0 8px 30px rgba(0,0,0,.25); transition: transform .25s, border-color .25s;
}
.glass:hover { transform: translateY(-3px); border-color: rgba(139,123,255,.55); }
.grid { display: grid; gap: 16px; margin-bottom: 18px; }
.g4 { grid-template-columns: repeat(4, 1fr); }
.g3 { grid-template-columns: repeat(3, 1fr); }
.g2 { grid-template-columns: repeat(2, 1fr); }
@media (max-width: 900px) { .g4, .g3 { grid-template-columns: repeat(2, 1fr); } .hero p { max-width: 100%; } }

.stat .ico { font-size: 1.5rem; }
.stat .lbl { color: #9aa6cf; font-size: .78rem; text-transform: uppercase; letter-spacing: .08em; margin-top: 6px; }
.stat .val { font-family: 'Poppins'; font-size: 2rem; font-weight: 700; line-height: 1.1; }
.stat .sub { color: #8f9bc4; font-size: .82rem; margin-top: 2px; }
.bar-top { height: 4px; border-radius: 4px; margin-bottom: 12px; }

/* chips */
.chip { white-space: nowrap; display: inline-block; padding: 3px 11px; border-radius: 99px; font-size: .74rem; font-weight: 600; margin-right: 6px; }
.chip.green { background: rgba(52,211,153,.18); color: #6ee7b7; }
.chip.amber { background: rgba(251,191,36,.18); color: #fcd34d; }
.chip.red   { background: rgba(251,113,133,.18); color: #fda4af; }
.chip.violet{ background: rgba(139,123,255,.2); color: #c4bcff; }
.chip.cyan  { background: rgba(34,211,238,.18); color: #67e8f9; }
.chip.pink  { background: rgba(255,111,181,.18); color: #ffa8d2; }

/* timeline */
.tl { position: relative; margin-left: 12px; padding-left: 26px; border-left: 2px dashed rgba(139,123,255,.4); }
.tl-item { position: relative; margin-bottom: 14px; }
.tl-item::before {
  content: ""; position: absolute; left: -35px; top: 18px; width: 14px; height: 14px; border-radius: 50%;
  background: var(--c, #8b7bff); box-shadow: 0 0 0 5px rgba(139,123,255,.18);
}
.tl-date { color: #9aa6cf; font-size: .78rem; }
.tl-title { font-weight: 600; }
.month { font-family: 'Poppins'; font-size: 1.05rem; margin: 18px 0 10px; color: #c4bcff; }

/* countdown */
.count { text-align: center; min-width: 74px; }
.count b { font-family: 'Poppins'; font-size: 2.1rem; display: block; line-height: 1; }
.count span { font-size: .7rem; color: #9aa6cf; text-transform: uppercase; letter-spacing: .1em; }
.row { display: flex; align-items: center; justify-content: space-between; gap: 14px; }

/* kanban */
.kcol-title { font-family: 'Poppins'; font-weight: 600; margin-bottom: 10px; }
.kcard { padding: 12px 14px; margin-bottom: 10px; border-radius: 14px; background: rgba(255,255,255,.06);
  border-left: 4px solid var(--c, #8b7bff); }
.kcard small { color: #9aa6cf; }

/* grade badge */
.grade { width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center;
  font-family: 'Poppins'; font-weight: 700; font-size: 1.1rem; }

/* native widgets */
div[data-testid="stMetric"] { background: rgba(255,255,255,.055); border: 1px solid rgba(255,255,255,.1);
  border-radius: 18px; padding: 14px 18px; }
.stButton > button, .stFormSubmitButton > button {
  border-radius: 14px; border: 0; color: #fff; font-weight: 600; padding: .5rem 1.2rem;
  background: linear-gradient(120deg, #7c5cff, #22d3ee); box-shadow: 0 6px 20px rgba(124,92,255,.35);
  transition: transform .15s, box-shadow .15s;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 10px 28px rgba(34,211,238,.35); color: #fff; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; }
.stTabs [data-baseweb="tab"] { border-radius: 12px; padding: 8px 16px; background: rgba(255,255,255,.05); }
.stTabs [aria-selected="true"] { background: rgba(139,123,255,.28) !important; }
div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] { border-radius: 16px; overflow: hidden; }
div[data-testid="stExpander"] { border-radius: 16px; border: 1px solid rgba(255,255,255,.1); background: rgba(255,255,255,.04); }
div[data-testid="stChatMessage"] { background: rgba(255,255,255,.05); border-radius: 18px; border: 1px solid rgba(255,255,255,.08); }
.stProgress > div > div > div > div { background: linear-gradient(90deg, #7c5cff, #22d3ee); }
hr { border-color: rgba(255,255,255,.08); }
.note { display: flex; align-items: center; gap: 14px; padding: 14px 16px; margin-bottom: 10px; border-radius: 16px;
  background: rgba(255,255,255,.055); border: 1px solid rgba(255,255,255,.1); border-left: 5px solid var(--c, #8b7bff); }
.note-ico { font-size: 1.5rem; }
.ticket { display: flex; align-items: stretch; padding: 0; overflow: hidden; margin-bottom: 12px; }
.ticket .date { min-width: 74px; text-align: center; padding: 12px 8px; color: #0b1020; font-family: 'Poppins';
  background: linear-gradient(160deg, var(--c, #8b7bff), rgba(255,255,255,.55)); }
.ticket .date b { display: block; font-size: 1.7rem; line-height: 1; }
.ticket .date span { font-size: .7rem; text-transform: uppercase; letter-spacing: .1em; font-weight: 600; }
.ticket .body { padding: 12px 16px; flex: 1; }
.book { border-radius: 6px 18px 18px 6px; border-left: 8px solid var(--c, #8b7bff); margin-bottom: 14px; }
.lib-btn { display: inline-block; margin-top: 10px; padding: 6px 14px; border-radius: 12px; font-weight: 600; font-size: .82rem;
  background: linear-gradient(120deg, #7c5cff, #22d3ee); color: #fff !important; text-decoration: none; }

/* sidebar navigation */
[class*="st-key-nav_"] button { background: transparent !important; box-shadow: none !important; justify-content: flex-start;
  text-align: left; font-weight: 500; border: 1px solid transparent; color: #c9d1ee; padding: .35rem .8rem; }
[class*="st-key-nav_"] button:hover { background: rgba(139,123,255,.16) !important; transform: none; color: #fff; }
[class*="st-key-nav_"] button[kind="primary"], [class*="st-key-nav_"] button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(120deg, rgba(124,92,255,.55), rgba(34,211,238,.32)) !important; color: #fff; border-color: rgba(255,255,255,.2); }
section[data-testid="stSidebar"] div[data-testid="stExpander"] { background: transparent; border: 0; }

.nav-head { font-size: .7rem; letter-spacing: .12em; text-transform: uppercase; color: #8f9bc4; margin: 14px 0 4px 6px; font-weight: 600; }
section[data-testid="stSidebar"] [class*="st-key-nav_"] { margin-bottom: -10px; }
section[data-testid="stSidebar"] [class*="st-key-nav_"] button { min-height: 36px; padding: .2rem .7rem; font-size: .9rem; }
/* clickable subjects */
details.subj { border-top: 1px solid rgba(255,255,255,.08); }
details.subj summary { list-style: none; cursor: pointer; padding: 8px 6px; border-radius: 10px; }
details.subj summary::-webkit-details-marker { display: none; }
details.subj summary:hover { background: rgba(139,123,255,.14); }
details.subj summary .row::after { content: "▸"; color: #8f9bc4; }
details.subj[open] summary .row::after { content: "▾"; }
details.subj .panel { padding: 10px 12px 12px; margin: 4px 0 8px; border-radius: 12px; background: rgba(255,255,255,.06); text-align: left; }
details.subj .syl { font-size: .88rem; color: #d7def5; max-height: 220px; overflow: auto; }

.gtop { align-items: start; }
details.subj summary .row > div:first-child { min-width: 0; }
details.credits { border-top: 0; margin: 8px 0 4px; }
details.credits summary { background: rgba(139,123,255,.14); }

/* mobile bottom navigation (hidden on desktop) */
.st-key-mobnav { display: none; }

/* responsive */
@media (hover: none) { .glass:hover { transform: none; } }
@media (max-width: 800px) {
  .st-key-mobnav { display: block; position: fixed; bottom: 0; left: 0; right: 0; z-index: 999;
    background: rgba(13,17,40,.97); backdrop-filter: blur(12px); border-top: 1px solid rgba(255,255,255,.12);
    padding: 6px 8px calc(6px + env(safe-area-inset-bottom, 0px)); }
  .st-key-mobnav [data-testid="stHorizontalBlock"] { flex-direction: row !important; flex-wrap: nowrap !important; gap: 6px !important; }
  .st-key-mobnav [data-testid="stColumn"], .st-key-mobnav [data-testid="column"] { min-width: 0 !important; width: auto !important; flex: 1 1 0 !important; }
  .st-key-mobnav button { padding: .3rem 0 !important; min-height: 44px; font-size: 1.15rem; width: 100%; }
}
@media (max-width: 700px) {
  .block-container { padding: 1rem .8rem 6rem !important; }
  .g2 { grid-template-columns: 1fr; }
  .hero { padding: 20px 18px; border-radius: 20px; }
  .hero h1 { font-size: 1.45rem; }
  .hero p { font-size: .9rem; max-width: 100%; }
  .hero::after { font-size: 56px; right: 12px; }
  .stat .val { font-size: 1.5rem; }
  .stat .lbl { font-size: .7rem; }
  .glass { padding: 14px; }
  .row { flex-wrap: wrap; }
  .tl { padding-left: 20px; margin-left: 8px; }
  .tl-item::before { left: -29px; }
  .stTabs [data-baseweb="tab-list"] { overflow-x: auto; flex-wrap: nowrap; }
  .stTabs [data-baseweb="tab"] { white-space: nowrap; padding: 8px 12px; }
  .stButton > button { min-height: 44px; }
  .ticket .date { min-width: 60px; }
  .note { flex-wrap: wrap; }
}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)


def esc(x):
    return html.escape(str(x))


def show(markup):
    # Collapse indentation so Markdown never treats the HTML as a code block.
    st.markdown("".join(line.strip() for line in markup.splitlines()), unsafe_allow_html=True)


def hero(icon, title, subtitle, tag="SR EduSphere"):
    show(f'<div class="hero" data-icon="{esc(icon)}"><span class="tag">{esc(tag)}</span>'
         f'<h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div>')


def chip(text, tone="violet"):
    return f'<span class="chip {tone}">{esc(text)}</span>'


def status_tone(status):
    s = str(status).lower()
    if s in ("completed", "complete", "done"):
        return "green"
    if s in ("in progress", "ongoing"):
        return "amber"
    return "violet"


def ring(pct, label="", size=96, color="#8b7bff", color2="#22d3ee"):
    pct = max(0, min(float(pct), 100))
    r, circ = 40, 2 * 3.14159 * 40
    off = circ * (1 - pct / 100)
    uid = f"g{int(pct)}{size}{color[1:]}{color2[1:]}"
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 100 100">'
        f'<defs><linearGradient id="{uid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{color}"/><stop offset="100%" stop-color="{color2}"/></linearGradient></defs>'
        f'<circle cx="50" cy="50" r="{r}" fill="none" stroke="rgba(255,255,255,.1)" stroke-width="9"/>'
        f'<circle cx="50" cy="50" r="{r}" fill="none" stroke="url(#{uid})" stroke-width="9" '
        f'stroke-linecap="round" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{off:.1f}" '
        f'transform="rotate(-90 50 50)"/>'
        f'<text x="50" y="55" text-anchor="middle" fill="#fff" font-size="19" font-weight="700" '
        f'font-family="Poppins">{pct:.0f}%</text></svg>'
        + (f'<div class="sub" style="text-align:center">{esc(label)}</div>' if label else "")
    )


def stat(icon, label, value, sub="", accent="violet"):
    return (f'<div class="glass stat"><div class="bar-top" style="background:{ACCENTS[accent]}"></div>'
            f'<div class="ico">{icon}</div><div class="lbl">{esc(label)}</div>'
            f'<div class="val">{esc(value)}</div><div class="sub">{esc(sub)}</div></div>')


def grid(cards, cols=4):
    show(f'<div class="grid g{cols}">' + "".join(cards) + "</div>")


def countdown(days):
    if days < 0:
        return '<div class="count"><b>✓</b><span>passed</span></div>'
    if days == 0:
        return '<div class="count"><b style="color:#fb7185">0</b><span>today!</span></div>'
    color = "#fb7185" if days <= 3 else "#fbbf24" if days <= 10 else "#34d399"
    return f'<div class="count"><b style="color:{color}">{days}</b><span>days left</span></div>'


def grade_badge(pct):
    if pct >= 90: g, c = "O", "green"
    elif pct >= 80: g, c = "A+", "green"
    elif pct >= 70: g, c = "A", "cyan"
    elif pct >= 60: g, c = "B+", "violet"
    elif pct >= 50: g, c = "B", "amber"
    else: g, c = "C", "red"
    bg = {"green": "rgba(52,211,153,.2)", "cyan": "rgba(34,211,238,.2)", "violet": "rgba(139,123,255,.25)",
          "amber": "rgba(251,191,36,.2)", "red": "rgba(251,113,133,.2)"}[c]
    return f'<div class="grade" style="background:{bg}">{g}</div>'


def bar(pct, color="#8b7bff", color2="#22d3ee", height=10):
    pct = max(0, min(float(pct), 100))
    return (f'<div style="background:rgba(255,255,255,.1);border-radius:99px;height:{height}px;overflow:hidden">'
            f'<div style="width:{pct:.1f}%;height:100%;border-radius:99px;'
            f'background:linear-gradient(90deg,{color},{color2})"></div></div>')


def ladder(rows):
    """rows: list of (label, pct, right_text) — a lightweight replacement for bar charts."""
    out = ['<div class="glass">']
    for label, pct, right in rows:
        out.append(f'<div style="margin:12px 0"><div class="row" style="margin-bottom:5px"><b>{esc(label)}</b>'
                   f'<span class="sub">{esc(right)}</span></div>{bar(pct)}</div>')
    out.append("</div>")
    show("".join(out))


SEV = {2: ("red", "#fb7185"), 1: ("amber", "#fbbf24"), 0: ("green", "#34d399")}


def alert_card(sev, icon, title, detail, when=""):
    tone, col = SEV[sev]
    return (f'<div class="note" style="--c:{col}"><div class="note-ico">{icon}</div>'
            f'<div style="flex:1"><div class="tl-title">{esc(title)}</div><div class="sub">{esc(detail)}</div></div>'
            + (chip(when, tone) if when else "") + "</div>")


def fmt_year(y):
    try:
        return str(int(float(y)))
    except (TypeError, ValueError):
        return ""


inject()

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

FILES = {
    "semesters": "semesters.csv", "courses": "courses.csv", "calendar": "academic_calendar.csv",
    "assessments": "assessments.csv", "scores": "scores.csv", "plan": "plan_checklist.csv",
    "attendance": "attendance.csv", "assignments": "assignments.csv", "library": "digital_library.csv",
}
DEFAULTS = {
    "semesters": ["semester", "status", "total_credits", "completed_credits"],
    "courses": ["semester", "course_code", "course_name", "credits", "syllabus", "status"],
    "calendar": ["academic_year", "semester", "date", "event_type", "title"],
    "assessments": ["semester", "course_code", "assessment_type", "date", "max_marks", "status"],
    "scores": ["semester", "course_code", "assessment_type", "score", "max_marks", "grade"],
    "plan": ["category", "item", "target_date", "status", "notes"],
    "attendance": ["semester", "course_code", "total_classes", "attended_classes", "min_required"],
    "assignments": ["semester", "course_code", "title", "due_date", "priority", "status", "notes"],
    "library": ["semester", "course_code", "title", "resource_type", "year", "link", "notes"],
}

@st.cache_resource
def get_gemini_client(api_key):
    return genai.Client(api_key=api_key)


# ───────────────────────── Supabase connection ─────────────────────────
try:
    SB_URL = st.secrets["SUPABASE_URL"]
    SB_KEY = st.secrets["SUPABASE_PUBLISHABLE_KEY"]
except (FileNotFoundError, KeyError):
    st.error("Check your Supabase settings in secrets.toml.")
    st.stop()

try:
    if "_supabase" not in st.session_state:
        st.session_state["_supabase"] = create_client(SB_URL, SB_KEY)
    db = st.session_state["_supabase"]
    session = db.auth.get_session()
except Exception:
    logger.exception("Supabase connection failed")
    st.error("Could not connect to Supabase. Check your settings.")
    st.stop()


# ───────────────────────── Data layer (unchanged logic) ─────────────────────────
@st.cache_data(ttl=300, show_spinner=False)
def load_data(dataset, user_id):
    path = DATA_DIR / FILES[dataset]
    try:
        response = (db.table("degree_os_data").select("data")
                    .eq("dataset", dataset).eq("user_id", user_id).limit(1).execute())
        rows = response.data or []
        if rows:
            df = pd.DataFrame(rows[0]["data"])
        else:
            df = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=DEFAULTS[dataset])
            records = json.loads(df.to_json(orient="records", date_format="iso"))
            try:
                db.table("degree_os_data").upsert(
                    {"user_id": user_id, "dataset": dataset, "data": records},
                    on_conflict="user_id,dataset").execute()
            except Exception:
                # e.g. the table's CHECK constraint doesn't allow this dataset name yet
                logger.exception(f"Could not create initial {dataset} row")
                st.session_state["_db_setup_needed"] = True
        for col in DEFAULTS[dataset]:
            if col not in df.columns:
                df[col] = ""
        return df[DEFAULTS[dataset] + [c for c in df.columns if c not in DEFAULTS[dataset]]]
    except Exception:
        logger.exception(f"Could not load {dataset} from Supabase")
        raise


def save_data(dataset, df):
    try:
        records = json.loads(df.to_json(orient="records", date_format="iso"))
        db.table("degree_os_data").upsert(
            {"user_id": str(session.user.id), "dataset": dataset, "data": records},
            on_conflict="user_id,dataset").execute()
        load_data.clear()
    except Exception:
        logger.exception(f"Could not save {dataset} to Supabase")
        st.error(f"Could not save {FILES[dataset]}.")


# ───────────────────────── Sign-in ─────────────────────────
if session is None:
    hero("🎓", "SR EduSphere", "Your Degree. Your Progress. Your Future.", tag="Welcome back")
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        with st.form("sign_in", clear_on_submit=True):
            st.subheader("Sign in")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            sign_in = st.form_submit_button("Sign in →", use_container_width=True)
        if sign_in:
            if not email.strip() or not password:
                st.warning("Enter your email and password.")
            else:
                try:
                    result = db.auth.sign_in_with_password({"email": email.strip(), "password": password})
                    if result.session is not None:
                        st.rerun()
                    else:
                        st.error("No session created. Check your account.")
                except Exception as e:
                    logger.exception("Sign in failed")
                    reason = str(getattr(e, "message", "") or e)
                    st.error(f"Sign in failed: {reason}")
                    if "confirm" in reason.lower():
                        st.info("Your email isn't confirmed yet. Confirm it from the email Supabase sent, or confirm the user in the Supabase dashboard.")
                    elif "invalid login" in reason.lower():
                        st.info("Wrong email or password, or this user doesn't exist in this Supabase project.")
    st.stop()

# ───────────────────────── Sidebar header ─────────────────────────
st.sidebar.markdown("## 🎓 SR EduSphere")
st.sidebar.caption(f"Signed in as {session.user.email}")

with st.spinner("Loading your Engineering Degree OS..."):
    data = {k: load_data(k, str(session.user.id)) for k in FILES}
if st.session_state.pop("_db_setup_needed", False):
    st.warning("Some new datasets (attendance, assignments, library) can't be saved yet. In the Supabase SQL Editor, "
               "update the `degree_os_data_dataset_check` constraint to allow them, then refresh.")

if data["plan"].empty and not (DATA_DIR / FILES["plan"]).exists():
    data["plan"] = pd.DataFrame([
        ["Semester Preparation", "Download current syllabus", str(date.today()), "Not Started", ""],
        ["Assessments", "Prepare for the next internal assessment", str(date.today() + timedelta(days=7)), "Not Started", ""],
        ["Projects", "Choose a mini-project problem statement", str(date.today() + timedelta(days=14)), "Not Started", ""],
        ["Documents", "Organise marksheets and certificates", str(date.today() + timedelta(days=30)), "Not Started", ""],
        ["Skills", "Complete one programming practice session", str(date.today() + timedelta(days=5)), "Not Started", ""],
        ["Internship/Placement", "Update resume", str(date.today() + timedelta(days=45)), "Not Started", ""],
    ], columns=DEFAULTS["plan"])
    save_data("plan", data["plan"])

sem, courses, calendar = data["semesters"].copy(), data["courses"].copy(), data["calendar"].copy()
assessments, scores, plan = data["assessments"].copy(), data["scores"].copy(), data["plan"].copy()
attendance, assignments, library = data["attendance"].copy(), data["assignments"].copy(), data["library"].copy()


def numeric(s):
    return pd.to_numeric(s, errors="coerce").fillna(0)


DONE = ["completed", "complete", "done"]
if not sem.empty:
    sem["semester"] = numeric(sem["semester"]).astype(int)
    sem["total_credits"] = numeric(sem["total_credits"])
    sem["completed_credits"] = numeric(sem["completed_credits"])
if not courses.empty:
    courses["semester"] = numeric(courses["semester"]).astype(int)
    courses["credits"] = numeric(courses["credits"])
if not assessments.empty:
    assessments["semester"] = numeric(assessments["semester"]).astype(int)
    assessments["date_parsed"] = pd.to_datetime(assessments["date"], errors="coerce")
if not calendar.empty:
    calendar["semester"] = numeric(calendar["semester"]).astype(int)
    calendar["date_parsed"] = pd.to_datetime(calendar["date"], errors="coerce")
if not scores.empty:
    scores["semester"] = numeric(scores["semester"]).astype(int)
    scores["score_num"] = numeric(scores["score"])
    scores["max_num"] = numeric(scores["max_marks"])
if not attendance.empty:
    attendance["semester"] = numeric(attendance["semester"]).astype(int)
    attendance["total_classes"] = numeric(attendance["total_classes"])
    attendance["attended_classes"] = numeric(attendance["attended_classes"])
    attendance["min_required"] = numeric(attendance["min_required"]).replace(0, 75)
if not assignments.empty:
    assignments["semester"] = numeric(assignments["semester"]).astype(int)
    assignments["due_parsed"] = pd.to_datetime(assignments["due_date"], errors="coerce")
if not library.empty:
    library["semester"] = numeric(library["semester"]).astype(int)


def days_until(ts):
    return (ts.date() - date.today()).days


def save_and_rerun(dataset, df, msg):
    save_data(dataset, df)
    st.toast(msg, icon="✅")
    st.rerun()


def cls(n):
    return f"{n} class" + ("" if n == 1 else "es")


def att_stats(attended, total, min_pct):
    """Return (percentage, classes_to_attend_in_a_row, classes_you_can_still_miss)."""
    min_pct = min_pct or 75
    pct = attended / total * 100 if total else 100.0
    need = 0
    if pct < min_pct and min_pct < 100:
        need = math.ceil((min_pct * total - 100 * attended) / (100 - min_pct))
    skip = max(0, math.floor(attended * 100 / min_pct - total)) if pct >= min_pct else 0
    return pct, need, skip


def build_notifications(window=7):
    out = []
    if not assessments.empty:
        for _, r in assessments[assessments["date_parsed"].notna()].iterrows():
            d = days_until(r["date_parsed"])
            if 0 <= d <= window and str(r["status"]).lower() not in DONE:
                out.append(dict(kind="Exams", sev=2 if d <= 2 else 1, icon="📝", days=d,
                                title=f"{r['assessment_type']} · {r['course_code']}",
                                detail=f"{r['date_parsed']:%a, %d %b} — time to revise.",
                                when="Today" if d == 0 else f"in {d}d"))
    if not assignments.empty:
        pend = assignments[~assignments["status"].astype(str).str.lower().isin(DONE)]
        for _, r in pend[pend["due_parsed"].notna()].iterrows():
            d = days_until(r["due_parsed"])
            high = str(r["priority"]).lower() == "high"
            if d < 0:
                sev, when = 2, f"{-d}d overdue"
            elif d <= window:
                sev, when = (2 if (d <= 2 or high) else 1), ("Today" if d == 0 else f"in {d}d")
            else:
                continue
            out.append(dict(kind="Assignments", sev=sev, icon="🗒️", days=d,
                            title=f"{r['title']} · {r['course_code']}",
                            detail=f"{str(r['priority']).title() or 'Normal'} priority · due {r['due_parsed']:%a, %d %b}",
                            when=when))
    if not attendance.empty:
        for _, r in attendance.iterrows():
            if r["total_classes"] <= 0:
                continue
            pct, need, skip = att_stats(r["attended_classes"], r["total_classes"], r["min_required"])
            m = r["min_required"]
            if pct < m:
                out.append(dict(kind="Attendance", sev=2, icon="⚠️", days=-999, when=f"{pct:.0f}%",
                                title=f"Attendance shortage · {r['course_code']}",
                                detail=f"Below {m:g}%. Attend the next {need} classes in a row to recover."))
            elif pct < m + 5:
                out.append(dict(kind="Attendance", sev=1, icon="🎯", days=-999, when=f"{pct:.0f}%",
                                title=f"Attendance borderline · {r['course_code']}",
                                detail="You can't miss any more classes." if skip == 0 else f"You can miss only {cls(skip)} more."))
    return sorted(out, key=lambda n: (-n["sev"], n["days"]))


st.session_state.setdefault("notif_window", 7)
st.session_state.setdefault("nav", "Dashboard")
notifications = build_notifications(st.session_state["notif_window"])
n_alerts = len(notifications)


def go(p):
    st.session_state["nav"] = p


NAV_GROUPS = {
    "": [("Dashboard", "🏠"), ("Notification Centre", "🔔"), ("Attendance Tracker", "🎯"), ("Assignment Manager", "🗒️"),
         ("Internal Assessments", "📝"), ("Plan & Checklist", "✅"), ("Semesters 1–8", "🗺️"), ("Courses & Syllabus", "📚"),
         ("University Syllabus", "🏛️"), ("Academic / Leave Calendar", "📅"), ("Digital Library", "📖"),
         ("Status Tracker", "🚦"), ("Scorecard", "🏆"), ("Ask Degree AI", "🤖"), ("Data Admin", "🛠️")],
}
page = st.session_state["nav"]
for group, items in NAV_GROUPS.items():
    st.sidebar.markdown(f'<div class="nav-head">{group}</div>' if group else '<div style="height:10px"></div>',
                        unsafe_allow_html=True)
    for p, ic in items:
        badge = f"  · {n_alerts}" if p == "Notification Centre" and n_alerts else ""
        st.sidebar.button(f"{ic} {p}{badge}", key=f"nav_{p}", on_click=go, args=(p,),
                          type="primary" if p == page else "secondary", use_container_width=True)
st.sidebar.divider()
if st.sidebar.button("Sign out", key="signout"):
    try:
        db.auth.sign_out({"scope": "local"})
    except Exception:
        logger.exception("Sign out failed")
    st.session_state.pop("_supabase", None)
    st.rerun()
st.sidebar.caption("Your academic data is securely stored in Supabase.")

# Bottom navigation bar for phones (CSS hides it on larger screens)
try:
    mob_box = st.container(key="mobnav")
except TypeError:  # older Streamlit without container keys
    mob_box = st.container()
with mob_box:
    for col, (ic, p) in zip(st.columns(5), [("🏠", "Dashboard"), ("🔔", "Notification Centre"), ("🎯", "Attendance Tracker"),
                                            ("🗒️", "Assignment Manager"), ("📖", "Digital Library")]):
        label = ic + (str(n_alerts) if p == "Notification Centre" and n_alerts else "")
        col.button(label, key=f"mob_{p}", on_click=go, args=(p,),
                   type="primary" if p == page else "secondary", use_container_width=True)


def row_form(dataset, df, idx, key, show_delete=True):
    """Edit (and optionally delete) one row of a dataset."""
    row = df.loc[idx]
    with st.form(f"rm_form_{key}_{idx}"):
        vals, cols = {}, st.columns(2)
        for n, col in enumerate(df.columns):
            cur = row[col]
            vals[col] = cols[n % 2].text_input(str(col).replace("_", " ").title(), value="" if pd.isna(cur) else str(cur),
                                               key=f"rm_{key}_{idx}_{col}")
        if show_delete:
            confirm = st.checkbox("Yes, delete this item", key=f"rm_conf_{key}_{idx}")
            b1, b2 = st.columns(2)
            do_update = b1.form_submit_button("💾 Update", use_container_width=True)
            do_delete = b2.form_submit_button("🗑️ Delete", use_container_width=True)
        else:
            do_update, do_delete, confirm = st.form_submit_button("💾 Update", use_container_width=True), False, False
    if do_update:
        new = df.copy().astype(object)
        for col, val in vals.items():
            orig = row[col]
            if isinstance(orig, numbers.Number) and not isinstance(orig, bool):
                try:
                    f = float(val)
                    val = int(f) if isinstance(orig, numbers.Integral) and f.is_integer() else f
                except ValueError:
                    val = orig.item() if hasattr(orig, "item") else orig
            new.at[idx, col] = val
        save_and_rerun(dataset, new, "Item updated")
    if do_delete:
        if confirm:
            save_and_rerun(dataset, df.drop(index=idx).reset_index(drop=True), "Item deleted")
        else:
            st.warning("Tick “Yes, delete this item” first.")


def row_manager(dataset, label_fn, key):
    """Pick one saved item from a list, then edit its fields or delete it."""
    df = data[dataset].reset_index(drop=True)
    if df.empty:
        st.info("Nothing to edit yet.")
        return
    idx = st.selectbox("Choose an item", list(df.index), format_func=lambda i: label_fn(df.loc[i]), key=f"rm_sel_{key}")
    row_form(dataset, df, idx, key)


def tidy_for_table(df):
    """Columns that mix text and numbers (e.g. a blank year next to 2024) can't be shown in a table; make them text."""
    df = df.copy()
    for col in df.columns:
        if df[col].dtype == object:
            kinds = {type(v) for v in df[col].dropna()}
            if len(kinds) > 1:
                df[col] = df[col].map(lambda v: "" if pd.isna(v) else str(int(v)) if isinstance(v, float) and v.is_integer() else str(v))
    return df


def table_editor(dataset, key):
    """Selectable table: pick rows / columns, then Edit · Delete rows · Delete columns."""
    base = tidy_for_table(data[dataset].reset_index(drop=True))
    ver = st.session_state.setdefault(f"tver_{key}", 0)  # bumping this clears the selection after a change
    needed = DEFAULTS[dataset]
    st.caption("💡 Tick the box at the start of a row, or click a column header, to select it — then use the buttons under the table.")
    sel_rows, sel_cols = [], []
    try:
        ev = st.dataframe(base, use_container_width=True, hide_index=True, key=f"tv_{key}_{ver}", on_select="rerun",
                          selection_mode=["multi-row", "multi-column"])
        sel_rows, sel_cols = list(ev.selection.rows), list(ev.selection.columns)
    except Exception:  # older Streamlit without selectable tables
        st.dataframe(base, use_container_width=True, hide_index=True)

    n = len(sel_rows)
    c1, c2, c3 = st.columns(3)
    with c1.popover("✏️ Edit row", use_container_width=True, disabled=(n != 1)):
        if n == 1:
            row_form(dataset, base, sel_rows[0], f"{key}_{ver}", show_delete=False)
    with c2.popover(f"🗑️ Delete row{'s' if n != 1 else ''}" + (f" ({n})" if n else ""), use_container_width=True, disabled=(n == 0)):
        st.warning(f"Delete {n} selected row{'s' if n != 1 else ''}? This can't be undone.")
        if st.button("Yes, delete", key=f"tdr_{key}_{ver}", use_container_width=True):
            st.session_state[f"tver_{key}"] = ver + 1
            save_and_rerun(dataset, base.drop(index=sel_rows).reset_index(drop=True), "Row(s) deleted")
    removable = [c for c in sel_cols if c not in needed]
    protected = [c for c in sel_cols if c in needed]
    with c3.popover("🧹 Delete column" + ("s" if len(sel_cols) != 1 else ""), use_container_width=True, disabled=(not sel_cols)):
        if protected:
            st.info("Needed by the app, so they can't be deleted: " + ", ".join(protected))
        if removable:
            st.warning("Delete column(s): " + ", ".join(removable) + "? This can't be undone.")
            if st.button("Yes, delete", key=f"tdc_{key}_{ver}", use_container_width=True):
                st.session_state[f"tver_{key}"] = ver + 1
                save_and_rerun(dataset, base.drop(columns=removable), "Column(s) deleted")
        else:
            st.caption("Select an extra column (one the app doesn't need) to delete it.")

    with st.expander("➕ Add rows / edit many cells"):
        edited = st.data_editor(base, num_rows="dynamic", use_container_width=True, hide_index=True, key=f"te_{key}_{ver}")
        if st.button("💾 Save changes", key=f"tes_{key}_{ver}"):
            blank = edited.replace("", pd.NA).isna().all(axis=1)  # drop completely empty rows
            st.session_state[f"tver_{key}"] = ver + 1
            save_and_rerun(dataset, edited[~blank].reset_index(drop=True), "Changes saved")


# ═════════════════════════ PAGES ═════════════════════════
if page == "Dashboard":
    hero("🚀", "My Engineering Degree OS", "Your Semester 1–8 academic command centre", tag="Dashboard")
    current = sem[sem["status"].astype(str).str.lower().eq("in progress")] if not sem.empty else pd.DataFrame()
    current_sem = int(current.iloc[0]["semester"]) if not current.empty else (int(sem["semester"].min()) if not sem.empty else 1)
    total_c = float(sem["total_credits"].sum()) if not sem.empty else 0
    done_c = float(sem["completed_credits"].sum()) if not sem.empty else 0
    completion = done_c / total_c * 100 if total_c else 0
    score_pct = (scores["score_num"].sum() / scores["max_num"].sum() * 100) if not scores.empty and scores["max_num"].sum() else 0

    grid([
        stat("📍", "Current semester", current_sem, "of 8", "violet"),
        f'<div class="glass stat" style="text-align:center"><div class="lbl">Degree completion</div>{ring(completion, "credits earned", 104)}</div>',
        stat("🎯", "Completed credits", f"{done_c:g} / {total_c:g}", "keep going!", "cyan"),
        stat("📈", "Score percentage", f"{score_pct:.1f}%", "from recorded marks", "pink"),
    ])

    upcoming = assessments[assessments["date_parsed"].notna() & (assessments["date_parsed"].dt.date >= date.today())].sort_values("date_parsed") if not assessments.empty else pd.DataFrame()
    holidays = calendar[calendar["date_parsed"].notna() & (calendar["date_parsed"].dt.date >= date.today())
                        & calendar["event_type"].astype(str).str.lower().isin(["holiday", "leave"])].sort_values("date_parsed") if not calendar.empty else pd.DataFrame()

    cards = []
    if not upcoming.empty:
        r = upcoming.iloc[0]
        cards.append(f'<div class="glass row"><div><div class="lbl" style="color:#9aa6cf">⏰ NEXT ASSESSMENT</div>'
                     f'<h3 style="margin:6px 0">{esc(r["assessment_type"])} · {esc(r["course_code"])}</h3>'
                     f'<div class="sub">{r["date_parsed"].date():%a, %d %b %Y}</div></div>{countdown(days_until(r["date_parsed"]))}</div>')
    else:
        cards.append('<div class="glass"><b>⏰ Next assessment</b><div class="sub">No future assessment recorded.</div></div>')
    if not holidays.empty:
        r = holidays.iloc[0]
        cards.append(f'<div class="glass row"><div><div class="lbl" style="color:#9aa6cf">🏖️ NEXT HOLIDAY / LEAVE</div>'
                     f'<h3 style="margin:6px 0">{esc(r["title"])}</h3>'
                     f'<div class="sub">{r["date_parsed"].date():%a, %d %b %Y}</div></div>{countdown(days_until(r["date_parsed"]))}</div>')
    else:
        cards.append('<div class="glass"><b>🏖️ Next holiday</b><div class="sub">No future holiday or leave recorded.</div></div>')
    grid(cards, 2)

    overall_att = (attendance["attended_classes"].sum() / attendance["total_classes"].sum() * 100) if not attendance.empty and attendance["total_classes"].sum() else None
    pend_n = int((~assignments["status"].astype(str).str.lower().isin(DONE)).sum()) if not assignments.empty else 0
    grid([stat("🎯", "Attendance", f"{overall_att:.1f}%" if overall_att is not None else "—", "overall across subjects", "green"),
          stat("🗒️", "Pending assignments", pend_n, "still to submit", "amber"),
          stat("🔔", "Alerts", n_alerts, "need your attention" if n_alerts else "all clear", "red" if n_alerts else "green")], 3)

    st.subheader("🔔 Needs attention")
    if notifications:
        show("".join(alert_card(n["sev"], n["icon"], n["title"], n["detail"], n["when"]) for n in notifications[:3]))
    else:
        st.success("All clear — nothing urgent right now 🎉")

elif page == "Semesters 1–8":
    hero("🗺️", "Your 8-Semester Journey", "Four years, eight milestones — see the credits you've earned in every subject.", tag="Roadmap")
    st.caption("👆 Click \"Credits earned\" on a semester to see its subjects, then click a subject for its syllabus.")
    cards = []
    icons = ["🌱", "🌿", "🔧", "⚙️", "💡", "🧠", "🚀", "🎓"]
    for i in range(1, 9):
        row = sem[sem["semester"] == i] if not sem.empty else pd.DataFrame()
        status, total, done = ("No data", 0.0, 0.0) if row.empty else (str(row.iloc[0]["status"]), float(row.iloc[0]["total_credits"]), float(row.iloc[0]["completed_credits"]))
        subj = courses[courses["semester"] == i] if not courses.empty else pd.DataFrame()
        rows_html, earned_sum, course_total = [], 0.0, 0.0
        done_list, prog_list, todo_list = [], [], []
        for _, c in subj.iterrows():
            cr = float(c["credits"])
            ok = str(c["status"]).lower() in DONE
            got = cr if ok else 0.0
            earned_sum += got
            course_total += cr
            low_status = str(c["status"]).lower()
            (done_list if ok else prog_list if low_status in ("in progress", "ongoing") else todo_list).append(
                (str(c["course_code"]), str(c["course_name"]), cr))
            tone = "green" if ok else ("amber" if str(c["status"]).lower() in ("in progress", "ongoing") else "violet")
            label = f"{got:g} / {cr:g}"
            code = str(c["course_code"])
            extra = []
            if not attendance.empty:
                ar = attendance[attendance["course_code"].astype(str) == code]
                if not ar.empty and ar.iloc[0]["total_classes"] > 0:
                    p_att, _, _ = att_stats(ar.iloc[0]["attended_classes"], ar.iloc[0]["total_classes"], ar.iloc[0]["min_required"])
                    extra.append(f"🎯 Attendance: {p_att:.1f}%")
            if not scores.empty:
                sc = scores[scores["course_code"].astype(str) == code]
                if not sc.empty and sc["max_num"].sum():
                    extra.append(f"🏆 Marks: {sc['score_num'].sum():g} / {sc['max_num'].sum():g}")
            if not assessments.empty:
                up = assessments[(assessments["course_code"].astype(str) == code) & assessments["date_parsed"].notna()
                                 & (assessments["date_parsed"].dt.date >= date.today())].sort_values("date_parsed")
                if not up.empty:
                    extra.append(f"📝 Next: {up.iloc[0]['assessment_type']} on {up.iloc[0]['date_parsed']:%d %b}")
            if not assignments.empty:
                pa = assignments[(assignments["course_code"].astype(str) == code)
                                 & ~assignments["status"].astype(str).str.lower().isin(DONE)]
                if len(pa):
                    extra.append(f"🗒️ {len(pa)} pending assignment" + ("" if len(pa) == 1 else "s"))
            syl = str(c["syllabus"]).strip()
            syl_html = esc(syl).replace("\n", "<br>") if syl and syl.lower() not in ("nan", "none") else "No syllabus added yet."
            extra_html = '<div style="margin-top:8px" class="sub">' + " · ".join(esc(x) for x in extra) + "</div>" if extra else ""
            panel = (f'<div class="panel">{chip(f"{cr:g} credits", "cyan")}{chip(str(c["status"]), tone)}'
                     f'{chip(f"Earned {got:g}", "green" if ok else "violet")}'
                     f'<div class="sub" style="margin:10px 0 4px"><b>Syllabus / Topics</b></div>'
                     f'<div class="syl">{syl_html}</div>{extra_html}</div>')
            rows_html.append(f'<details class="subj"><summary><div class="row"><div style="text-align:left"><b>{esc(code)}</b>'
                             f'<div class="sub">{esc(c["course_name"])}</div></div><div style="margin-left:auto;margin-right:6px;flex-shrink:0">{chip(label, tone)}</div>'
                             f'</div></summary>{panel}</details>')
        body = "".join(rows_html) or '<div class="sub" style="padding:8px 0">No courses added yet.</div>'
        # Prefer the subject-wise numbers; fall back to the semester table when no courses exist.
        earned, full = (earned_sum, course_total) if course_total else (done, total)
        pct = earned / full * 100 if full else 0
        note = (f"Earned {earned:g} of {full:g} credits · Remaining {max(full - earned, 0):g}" if course_total
                else f"Earned {earned:g} of {full:g} credits. Add subjects to see them here.")
        # Only "Credits earned" is visible; clicking it reveals the progress bar and the subjects.
        credits_html = (f'<details class="subj credits"><summary><div class="row"><div class="sub">Credits earned: '
                        f'<b>{earned:g}</b> / {full:g}</div></div></summary>'
                        f'<div class="panel">{bar(pct)}<div class="sub" style="margin-top:6px">{note}</div></div>{body}</details>')
        cards.append(f'<div class="glass"><div class="row"><div><div style="font-size:1.6rem">{icons[i-1]}</div>'
                     f'<h3 style="margin:2px 0;font-size:1.15rem;white-space:nowrap">Semester {i}</h3>{chip(status, status_tone(status))}</div>'
                     f'<div>{ring(pct, "", 72)}</div></div>'
                     f'{credits_html}</div>')
    show('<div class="grid g4 gtop">' + "".join(cards) + "</div>")  # 4 semesters per row

    with st.expander("✏️ Edit, delete & save"):
        st.caption("Set a subject's status to Completed to count its credits as earned.")
        e1, e2 = st.tabs(["🗺️ Semesters", "📚 Subjects & credits"])
        with e1:
            st.markdown("**Edit or delete one semester**")
            row_manager("semesters", lambda r: f"Semester {r['semester']} · {r['status']}", "sem")
            st.markdown("**Or work on the whole table**")
            table_editor("semesters", "sem_page")
        with e2:
            st.markdown("**Edit or delete one subject**")
            row_manager("courses", lambda r: f"Sem {r['semester']} · {r['course_code']} · {r['course_name']}", "course")
            st.markdown("**Or edit the whole table**")
            table_editor("courses", "courses_page")

elif page == "Courses & Syllabus":
    hero("📚", "Courses & Syllabus", "Every subject, credit and topic in one place.", tag="Courses")
    if courses.empty:
        st.warning("No course records found. Add courses in Data Admin.")
    else:
        selected = st.radio("Semester", list(range(1, 9)), horizontal=True, format_func=lambda x: f"Sem {x}")
        view = courses[courses["semester"] == selected]
        if view.empty:
            st.info("No courses have been added for this semester yet.")
        else:
            n_done = int(view["status"].astype(str).str.lower().isin(DONE).sum())
            grid([stat("📘", "Courses", len(view), f"Semester {selected}", "violet"),
                    stat("🎟️", "Credits", f"{view['credits'].sum():g}", "total this semester", "cyan"),
                    stat("✅", "Completed", n_done, f"of {len(view)}", "green")], 3)
            for _, r in view.iterrows():
                with st.expander(f"{r['course_code']} · {r['course_name']}"):
                    show(chip(f"{r['credits']:g} credits", "cyan") + chip(r["status"], status_tone(r["status"])))
                    st.markdown("**Syllabus / Topics**")
                    st.write(r["syllabus"])
            with st.expander("📊 Table view"):
                st.dataframe(view, use_container_width=True, hide_index=True)

elif page == "University Syllabus":
    hero("🏛️", "University Syllabus", "Your official reference for regulations and curriculum.", tag="Reference")
    total_c = float(sem["total_credits"].sum()) if not sem.empty else 0
    grid([stat("⏳", "Programme duration", "4 years", "Engineering degree", "violet"),
            stat("🗓️", "Total semesters", "8", "Semester 1–8", "cyan"),
            stat("🎟️", "Credits in Degree OS", f"{total_c:g}", "entered so far", "pink")], 3)
    st.info("Enter the verified university curriculum details and refer to your official university syllabus for regulations.")
    st.subheader("🔗 Syllabus reference")
    st.text_input("University syllabus source / reference", key="university_syllabus_reference",
                  placeholder="Paste official university syllabus URL or document reference")
    st.caption("Official regulations, credit requirements and syllabus content must be verified against your university's published documents.")

elif page == "Academic / Leave Calendar":
    hero("📅", "Academic & Leave Calendar", "Never miss a holiday, exam window or deadline.", tag="Calendar")
    if calendar.empty:
        st.warning("No calendar records found. Add records in Data Admin.")
    else:
        c1, c2, c3 = st.columns(3)
        year = c1.selectbox("Academic year", ["All"] + sorted(calendar["academic_year"].dropna().astype(str).unique().tolist()))
        semester = c2.selectbox("Semester", ["All"] + list(range(1, 9)))
        view = calendar.copy()
        if year != "All":
            view = view[view["academic_year"].astype(str) == year]
        if semester != "All":
            view = view[view["semester"] == semester]
        ev = c3.selectbox("Event type", ["All"] + sorted(view["event_type"].dropna().astype(str).unique().tolist()))
        if ev != "All":
            view = view[view["event_type"].astype(str) == ev]
        view = view.sort_values("date_parsed", na_position="last")
        st.caption(f"{len(view)} events")
        tones = {"holiday": "#34d399", "leave": "#fbbf24", "exam": "#fb7185", "assessment": "#fb7185"}
        if view.empty:
            st.info("No events found for the selected filters.")
        else:
            tab1, tab2 = st.tabs(["🕒 Timeline", "📊 Table"])
            with tab1:
                parts, last_month = ['<div class="tl">'], None
                for _, r in view.iterrows():
                    dt = r["date_parsed"]
                    month = dt.strftime("%B %Y") if pd.notna(dt) else "Undated"
                    if month != last_month:
                        parts.append(f'<div class="month">{month}</div>')
                        last_month = month
                    color = tones.get(str(r["event_type"]).lower(), "#8b7bff")
                    when = dt.strftime("%a, %d %b") if pd.notna(dt) else "—"
                    parts.append(f'<div class="tl-item" style="--c:{color}"><div class="glass" style="padding:12px 16px">'
                                 f'<div class="tl-date">{when} · Sem {r["semester"]}</div>'
                                 f'<div class="tl-title">{esc(r["title"])}</div>{chip(r["event_type"], "violet")}</div></div>')
                parts.append("</div>")
                show("".join(parts))
            with tab2:
                st.dataframe(view.drop(columns=["date_parsed"], errors="ignore"), use_container_width=True, hide_index=True)

elif page == "Internal Assessments":
    hero("📝", "Internal Assessments", "Countdowns, dates and everything you need to prepare.", tag="Assessments")
    if assessments.empty:
        st.warning("No assessment records found. Add records in Data Admin.")
    else:
        c1, c2 = st.columns(2)
        sel = c1.selectbox("Semester", ["All"] + list(range(1, 9)))
        types = ["All"] + sorted(assessments["assessment_type"].dropna().astype(str).unique().tolist())
        atype = c2.selectbox("Assessment type", types)
        view = assessments.copy()
        if sel != "All":
            view = view[view["semester"] == sel]
        if atype != "All":
            view = view[view["assessment_type"].astype(str) == atype]
        view = view.sort_values("date_parsed", na_position="last")
        up = view[view["date_parsed"].notna() & (view["date_parsed"].dt.date >= date.today())]
        grid([stat("📋", "Total", len(view), "matching filters", "violet"),
                stat("⏳", "Upcoming", len(up), "still ahead", "amber"),
                stat("✔️", "Past", len(view) - len(up), "already held", "green")], 3)
        if up.empty:
            st.info("No upcoming assessments match the selected filters.")
        else:
            st.subheader("Coming up")
            grid([f'<div class="glass row"><div><h4 style="margin:0">{esc(r["assessment_type"])}</h4>'
                    f'<div class="sub">{esc(r["course_code"])} · Sem {r["semester"]} · {r["date_parsed"]:%d %b %Y}</div>'
                    f'<div style="margin-top:6px">{chip("Max " + str(r["max_marks"]), "cyan")}{chip(r["status"], status_tone(r["status"]))}</div></div>'
                    f'{countdown(days_until(r["date_parsed"]))}</div>' for _, r in up.head(6).iterrows()], 3)
        with st.expander("📊 Full table"):
            st.dataframe(view.drop(columns=["date_parsed"], errors="ignore"), use_container_width=True, hide_index=True)

elif page == "Status Tracker":
    hero("🚦", "Status Tracker", "A kanban view of every course — edit below to move cards.", tag="Tracker")
    tracker = courses.copy()
    tracker["status"] = tracker["status"].fillna("Not Started").astype(str)
    low = tracker["status"].str.lower()
    buckets = {
        "✅ Completed": (tracker[low.isin(DONE)], "#34d399"),
        "🔥 In Progress": (tracker[low.isin(["in progress", "ongoing"])], "#fbbf24"),
        "🌙 Not Started": (tracker[~low.isin(DONE + ["in progress", "ongoing"])], "#8b7bff"),
    }
    pct = len(buckets["✅ Completed"][0]) / len(tracker) * 100 if len(tracker) else 0
    st.progress(min(pct / 100, 1.0), text=f"Overall course completion: {pct:.1f}%")
    for col, (title, (df, color)) in zip(st.columns(3), buckets.items()):
        with col:
            body = "".join(f'<div class="kcard" style="--c:{color}"><b>{esc(r["course_name"])}</b><br>'
                           f'<small>{esc(r["course_code"])} · Sem {r["semester"]}</small></div>' for _, r in df.iterrows())
            show(f'<div class="kcol-title">{title} · {len(df)}</div>{body or "<small>Nothing here</small>"}')
    with st.expander("✏️ Edit statuses"):
        table_editor("courses", "status_tracker")

elif page == "Scorecard":
    hero("🏆", "Scorecard", "Your recorded marks, grades and semester trends.", tag="Performance")
    if scores.empty:
        st.info("No score records available. Add assessment scores in Data Admin.")
    else:
        tot, mx = scores["score_num"].sum(), scores["max_num"].sum()
        pct = tot / mx * 100 if mx > 0 else 0
        grid([f'<div class="glass stat" style="text-align:center"><div class="lbl">Overall</div>{ring(pct, "", 110)}</div>',
                stat("🧮", "Total marks", f"{tot:g}", "obtained", "violet"),
                stat("🎯", "Maximum marks", f"{mx:g}", "possible", "cyan"),
                stat("📊", "Assessments", len(scores), "recorded", "pink")])
        st.subheader("Assessment-wise")
        cards = []
        for _, r in scores.iterrows():
            p = r["score_num"] / r["max_num"] * 100 if r["max_num"] else 0
            cards.append(f'<div class="glass row"><div><b>{esc(r["course_code"])}</b>'
                         f'<div class="sub">{esc(r["assessment_type"])} · Sem {r["semester"]}</div>'
                         f'<div style="margin-top:4px">{r["score_num"]:g} / {r["max_num"]:g} · {p:.0f}%</div></div>{grade_badge(p)}</div>')
        grid(cards, 3)
        st.subheader("Semester-wise performance")
        summ = scores.groupby("semester").agg(obtained=("score_num", "sum"), maximum=("max_num", "sum"))
        summ["percentage"] = (summ["obtained"] / summ["maximum"] * 100).fillna(0)
        ladder([(f"Semester {int(s)}", row["percentage"], f"{row['obtained']:g} / {row['maximum']:g}") for s, row in summ.iterrows()])
        with st.expander("📊 Raw table"):
            st.dataframe(scores, use_container_width=True, hide_index=True)
    st.caption("This percentage is based on recorded marks, not an official university CGPA.")

elif page == "Plan & Checklist":
    hero("✅", "Plan & Checklist", "Small steps, tracked daily, add up to a degree.", tag="Planner")
    cl = plan.copy()
    cl["status"] = cl["status"].fillna("Not Started").astype(str)
    done = int(cl["status"].str.lower().isin(DONE).sum())
    grid([stat("📌", "Total tasks", len(cl), "", "violet"), stat("🏁", "Completed", done, "", "green"),
            stat("⏳", "Pending", len(cl) - done, "", "amber")], 3)
    if len(cl):
        st.progress(done / len(cl), text=f"Checklist completion: {done / len(cl) * 100:.1f}%")
    cat_icons = {"Semester Preparation": "📖", "Assessments": "📝", "Projects": "🛠️", "Documents": "🗂️", "Skills": "💻", "Internship/Placement": "💼"}
    cards = []
    for cat, grp in cl.groupby("category"):
        items = "".join(f'<div style="margin:6px 0">{"✅" if str(r["status"]).lower() in DONE else "⬜"} {esc(r["item"])} '
                        f'<small style="color:#9aa6cf">· {esc(r["target_date"])}</small></div>' for _, r in grp.iterrows())
        cards.append(f'<div class="glass"><h4 style="margin:0 0 6px">{cat_icons.get(cat, "📌")} {esc(cat)}</h4>{items}</div>')
    grid(cards, 3)
    with st.expander("✏️ Edit checklist", expanded=False):
        table_editor("plan", "plan")

elif page == "Attendance Tracker":
    hero("🎯", "Attendance Tracker", "Know how many classes you can miss — before it becomes a shortage.", tag="Attendance")
    names = dict(zip(courses["course_code"].astype(str), courses["course_name"].astype(str))) if not courses.empty else {}
    tab_subj, tab_calc, tab_upd = st.tabs(["📚 Subjects", "🧮 Minimum calculator", "✏️ Update"])

    with tab_subj:
        if attendance.empty:
            st.info("No attendance records yet. Add your subjects in the ✏️ Update tab.")
        else:
            sems = ["All"] + sorted(attendance["semester"].unique().tolist())
            sel = st.radio("Semester", sems, horizontal=True, format_func=lambda x: x if x == "All" else f"Sem {x}")
            view = attendance if sel == "All" else attendance[attendance["semester"] == sel]
            rows = []
            for _, r in view.iterrows():
                pct, need, skip = att_stats(r["attended_classes"], r["total_classes"], r["min_required"])
                rows.append((pct, r, need, skip))
            rows.sort(key=lambda x: (x[1]["total_classes"] == 0, x[0] - x[1]["min_required"]))  # most at-risk first, empty last
            n_safe = sum(1 for p, r, _, _ in rows if r["total_classes"] > 0 and p >= r["min_required"] + 5)
            n_warn = sum(1 for p, r, _, _ in rows if r["total_classes"] > 0 and r["min_required"] <= p < r["min_required"] + 5)
            n_short = sum(1 for p, r, _, _ in rows if r["total_classes"] > 0 and p < r["min_required"])
            tot_h, tot_a = view["total_classes"].sum(), view["attended_classes"].sum()
            grid([stat("📍", "Overall", f"{(tot_a / tot_h * 100) if tot_h else 0:.1f}%", f"{tot_a:g} of {tot_h:g} classes", "violet"),
                  stat("🟢", "Safe", n_safe, "subjects", "green"),
                  stat("🟡", "Borderline", n_warn, "subjects", "amber"),
                  stat("🔴", "Shortage", n_short, "subjects", "red")])
            cards = []
            for pct, r, need, skip in rows:
                m = r["min_required"]
                if r["total_classes"] == 0:
                    tone, c1, c2, label, msg = "violet", "#8b7bff", "#22d3ee", "No classes yet", "Nothing recorded for this subject."
                elif pct < m:
                    tone, c1, c2, label = "red", "#fb7185", "#fbbf24", "Shortage"
                    msg = f"Attend the next {need} classes in a row to reach {m:g}%."
                elif pct < m + 5:
                    tone, c1, c2, label = "amber", "#fbbf24", "#fde68a", "Borderline"
                    msg = "You can't miss any more classes." if skip == 0 else f"You can miss only {cls(skip)} more."
                else:
                    tone, c1, c2, label = "green", "#34d399", "#22d3ee", "Safe"
                    msg = f"You can safely miss up to {cls(skip)}."
                nm = names.get(str(r["course_code"]), "")
                cards.append(f'<div class="glass" style="text-align:center">{ring(0 if r["total_classes"] == 0 else min(pct, 100), "", 96, c1, c2)}'
                             f'<h4 style="margin:6px 0 0">{esc(r["course_code"])}</h4><div class="sub">{esc(nm)}</div>'
                             f'<div class="sub">{r["attended_classes"]:g} / {r["total_classes"]:g} classes · min {m:g}%</div>'
                             f'<div style="margin:8px 0">{chip(label, tone)}</div><div class="sub">{esc(msg)}</div></div>')
            grid(cards, 3)

    with tab_calc:
        st.caption("Find out how many classes you can miss, or must attend, to stay above the minimum.")
        mode = st.radio("Start from", ["A subject I track", "Enter numbers manually"], horizontal=True)
        held0, att0, min0, sfx = 40, 30, 75, "manual"
        if mode == "A subject I track" and not attendance.empty:
            code = st.selectbox("Subject", attendance["course_code"].astype(str).tolist())
            row = attendance[attendance["course_code"].astype(str) == code].iloc[0]
            held0, att0, min0, sfx = int(row["total_classes"]), int(row["attended_classes"]), int(row["min_required"]), code
        c1, c2, c3 = st.columns(3)
        held = c1.number_input("Classes held so far", min_value=0, value=held0, step=1, key=f"ch_{sfx}")
        att = c2.number_input("Classes attended", min_value=0, max_value=int(held), value=min(att0, int(held)), step=1, key=f"ca_{sfx}")
        target = c3.slider("Minimum required (%)", 50, 95, min(max(min0, 50), 95), key=f"ct_{sfx}")
        miss = st.slider("What if I miss the next … classes?", 0, 30, 0, key=f"cm_{sfx}")
        pct, need, skip = att_stats(att, held, target)
        after = att / (held + miss) * 100 if (held + miss) else 100.0
        grid([stat("📍", "Current", f"{pct:.1f}%", f"{att} / {held} classes", "green" if pct >= target else "red"),
              stat("🛋️", "Can still miss", skip, "classes and stay safe", "green"),
              stat("🏃", "Must attend", need, "classes in a row to recover", "amber" if need else "green"),
              stat("🔮", f"After missing {miss}", f"{after:.1f}%", "projected", "red" if after < target else "cyan")])
        if pct < target:
            show(alert_card(2, "⚠️", "You are below the minimum", f"Attend the next {need} classes without a break to reach {target}%."))
        elif after < target:
            show(alert_card(1, "🎯", f"Missing {miss} classes would drop you below {target}%", f"You can miss at most {skip} classes."))
        else:
            show(alert_card(0, "✅", "You're in the safe zone", f"You can miss up to {skip} classes and still stay at {target}% or above."))

    with tab_upd:
        st.markdown("#### ➕ Log today's classes")
        if attendance.empty:
            st.info("Add your subjects in the table below first.")
        else:
            with st.form("att_log", clear_on_submit=True):
                c1, c2, c3 = st.columns(3)
                code = c1.selectbox("Subject", attendance["course_code"].astype(str).tolist())
                held_n = c2.number_input("Classes held", 1, 10, 1)
                att_n = c3.number_input("Classes you attended", 0, 10, 1)
                if st.form_submit_button("Add to attendance", use_container_width=True):
                    if att_n > held_n:
                        st.error("Attended classes cannot be more than classes held.")
                    else:
                        df = attendance.copy()
                        i = df.index[df["course_code"].astype(str) == code][0]
                        df.loc[i, "total_classes"] += held_n
                        df.loc[i, "attended_classes"] += att_n
                        save_and_rerun("attendance", df, "Attendance updated")
        st.markdown("#### ✏️ Edit or delete a subject")
        row_manager("attendance", lambda r: f"Sem {r['semester']} · {r['course_code']}", "att")
        with st.expander("✏️ Edit all attendance data (add subjects here)"):
            table_editor("attendance", "att")

elif page == "Assignment Manager":
    hero("🗒️", "Assignment Manager", "Deadlines, priorities and progress — nothing slips through.", tag="Assignments")
    PRI = {"high": ("red", "#fb7185"), "medium": ("amber", "#fbbf24"), "low": ("green", "#34d399")}
    if assignments.empty:
        st.info("No assignments yet — add your first one below.")
    else:
        a = assignments.copy()
        a["_days"] = a["due_parsed"].apply(lambda x: days_until(x) if pd.notna(x) else None)
        a["_done"] = a["status"].astype(str).str.lower().isin(DONE)
        pri = st.radio("Priority", ["All", "High", "Medium", "Low"], horizontal=True)
        if pri != "All":
            a = a[a["priority"].astype(str).str.lower() == pri.lower()]
        pend = a[~a["_done"]].sort_values("due_parsed", na_position="last")
        overdue = pend[pend["_days"].notna() & (pend["_days"] < 0)]
        week = pend[pend["_days"].notna() & (pend["_days"] >= 0) & (pend["_days"] <= 7)]
        later = pend[~pend.index.isin(overdue.index) & ~pend.index.isin(week.index)]
        done_df = a[a["_done"]]
        grid([stat("📌", "Pending", len(pend), "to submit", "violet"), stat("🔥", "Overdue", len(overdue), "act now", "red"),
              stat("⏰", "Due this week", len(week), "next 7 days", "amber"), stat("✅", "Completed", len(done_df), "submitted", "green")])
        if len(a):
            st.progress(len(done_df) / len(a), text=f"{len(done_df) / len(a) * 100:.0f}% of assignments completed")

        def tickets(df):
            if df.empty:
                return '<div class="glass sub">Nothing here 🎉</div>'
            out = []
            for _, r in df.iterrows():
                tone, col = PRI.get(str(r["priority"]).lower(), ("violet", "#8b7bff"))
                dd = r["due_parsed"]
                day, mon = (f"{dd:%d}", f"{dd:%b}") if pd.notna(dd) else ("—", "TBD")
                d = r["_days"]
                when = "" if d is None or pd.isna(d) else (f"{-int(d)}d overdue" if d < 0 else "Due today" if d == 0 else f"in {int(d)}d")
                note = f'<div class="sub">{esc(r["notes"])}</div>' if str(r["notes"]).strip() not in ("", "nan", "None") else ""
                out.append(f'<div class="glass ticket" style="--c:{col}"><div class="date"><b>{day}</b><span>{mon}</span></div>'
                           f'<div class="body"><div class="row"><b>{esc(r["title"])}</b>{chip(when, tone) if when else ""}</div>'
                           f'<div style="margin-top:4px">{chip(r["course_code"], "cyan")}{chip(str(r["priority"]).title() or "Normal", tone)}'
                           f'{chip("Sem " + str(r["semester"]), "violet")}</div>{note}</div></div>')
            return "".join(out)

        t1, t2, t3, t4 = st.tabs([f"🔥 Overdue ({len(overdue)})", f"⏰ This week ({len(week)})",
                                  f"🗓️ Later ({len(later)})", f"✅ Done ({len(done_df)})"])
        with t1: show(tickets(overdue))
        with t2: show(tickets(week))
        with t3: show(tickets(later))
        with t4: show(tickets(done_df))

        if not pend.empty:
            with st.form("mark_done"):
                picks = st.multiselect("Mark as completed", list(pend.index),
                                       format_func=lambda i: f"{assignments.loc[i, 'course_code']} · {assignments.loc[i, 'title']}")
                if st.form_submit_button("✅ Mark selected as completed") and picks:
                    df = data["assignments"].copy()
                    df.loc[picks, "status"] = "Completed"
                    save_and_rerun("assignments", df, "Assignments updated")

    with st.expander("➕ Add an assignment"):
        with st.form("add_assignment", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            n_sem = c1.number_input("Semester", 1, 8, 1)
            n_code = c2.text_input("Course code")
            n_pri = c3.selectbox("Priority", ["High", "Medium", "Low"], index=1)
            n_title = st.text_input("Title")
            c4, c5 = st.columns(2)
            n_due = c4.date_input("Due date", value=date.today() + timedelta(days=7))
            n_note = c5.text_input("Notes (optional)")
            if st.form_submit_button("Add assignment", use_container_width=True):
                if not n_title.strip():
                    st.warning("Enter a title.")
                else:
                    new = pd.DataFrame([[int(n_sem), n_code.strip(), n_title.strip(), str(n_due), n_pri, "Pending", n_note]],
                                       columns=DEFAULTS["assignments"])
                    save_and_rerun("assignments", pd.concat([data["assignments"], new], ignore_index=True), "Assignment added")
    with st.expander("✏️ Edit or delete an assignment"):
        row_manager("assignments", lambda r: f"{r['course_code']} · {r['title']} (due {r['due_date']})", "asg")
    with st.expander("✏️ Edit all assignments"):
        table_editor("assignments", "asg")

elif page == "Notification Centre":
    hero("🔔", "Notification Centre", "Exam reminders, assignment deadlines and attendance warnings in one inbox.", tag="Alerts")
    st.slider("Remind me about exams and deadlines within … days", 1, 30, key="notif_window")
    urgent = [n for n in notifications if n["sev"] == 2]
    soon = [n for n in notifications if n["sev"] == 1]
    grid([stat("🔴", "Urgent", len(urgent), "act today", "red"), stat("🟡", "Heads-up", len(soon), "coming soon", "amber"),
          stat("📬", "Total", len(notifications), f"next {st.session_state['notif_window']} days", "violet")], 3)
    kinds = ["All", "Exams", "Assignments", "Attendance"]
    tabs = st.tabs([f"{'📥' if k == 'All' else {'Exams': '📝', 'Assignments': '🗒️', 'Attendance': '🎯'}[k]} {k} "
                    f"({len(notifications) if k == 'All' else sum(1 for n in notifications if n['kind'] == k)})" for k in kinds])
    for tab, k in zip(tabs, kinds):
        with tab:
            items = [n for n in notifications if k == "All" or n["kind"] == k]
            if items:
                show("".join(alert_card(n["sev"], n["icon"], n["title"], n["detail"], n["when"]) for n in items))
            else:
                st.success("All clear 🎉 — nothing needs your attention here.")
    st.caption("Alerts are generated live from your assessments, assignments and attendance records.")

elif page == "Digital Library":
    hero("📖", "Digital Library", "Textbooks, PDFs and previous question papers — one shelf for every semester.", tag="Library")
    lib = library.copy()
    lib["_type"] = lib["resource_type"].astype(str).str.lower().apply(
        lambda t: "book" if "textbook" in t or "book" in t else "qp" if ("question" in t or "paper" in t) else "pdf")
    grid([stat("📚", "Resources", len(lib), "in your library", "violet"),
          stat("📘", "Textbooks", int((lib["_type"] == "book").sum()), "", "cyan"),
          stat("🗂️", "Question papers", int((lib["_type"] == "qp").sum()), "previous years", "pink")], 3)
    f1, f2 = st.columns([3, 1])
    q = f1.text_input("🔎 Search", placeholder="Search by title, course code or notes…")
    sem_f = f2.selectbox("Semester", ["All"] + list(range(1, 9)))
    if q.strip():
        mask = (lib["title"].astype(str) + " " + lib["course_code"].astype(str) + " " + lib["notes"].astype(str)).str.contains(q.strip(), case=False, na=False)
        lib = lib[mask]
    if sem_f != "All":
        lib = lib[lib["semester"] == sem_f]

    STYLE = {"book": ("📘 Textbook", "cyan", "#22d3ee"), "pdf": ("📄 PDF / Notes", "violet", "#8b7bff"), "qp": ("🗂️ Question paper", "pink", "#ff6fb5")}

    def shelf(df):
        if df.empty:
            st.info("No resources here yet — add one below.")
            return
        cards = []
        for _, r in df.sort_values(["semester", "course_code"]).iterrows():
            label, tone, col = STYLE[r["_type"]]
            link = str(r["link"]).strip()
            btn = (f'<a class="lib-btn" href="{esc(link)}" target="_blank" rel="noopener noreferrer">Open ↗</a>'
                   if link.lower().startswith(("http://", "https://")) else '<span class="sub">No link added</span>')
            yr = fmt_year(r["year"])
            note = f'<div class="sub" style="margin-top:4px">{esc(r["notes"])}</div>' if str(r["notes"]).strip() not in ("", "nan", "None") else ""
            cards.append(f'<div class="glass book" style="--c:{col}"><div class="row"><b>{esc(r["title"])}</b>{chip(label, tone)}</div>'
                         f'<div class="sub">{esc(r["course_code"])} · Sem {r["semester"]}{" · " + yr if yr else ""}</div>{note}{btn}</div>')
        grid(cards, 3)

    t_all, t_book, t_pdf, t_qp = st.tabs(["🗄️ All", "📘 Textbooks", "📄 PDFs / Notes", "🗂️ Question papers"])
    with t_all: shelf(lib)
    with t_book: shelf(lib[lib["_type"] == "book"])
    with t_pdf: shelf(lib[lib["_type"] == "pdf"])
    with t_qp: shelf(lib[lib["_type"] == "qp"])

    with st.expander("➕ Add a resource"):
        st.caption("Paste a Google Drive, OneDrive or website link to the file.")
        with st.form("add_resource", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            r_sem = c1.number_input("Semester", 1, 8, 1)
            r_code = c2.text_input("Course code")
            r_type = c3.selectbox("Type", ["Textbook", "PDF / Notes", "Question Paper"])
            r_title = st.text_input("Title")
            c4, c5 = st.columns(2)
            r_year = c4.text_input("Year (for question papers)")
            r_link = c5.text_input("Link (https://…)")
            r_note = st.text_input("Notes (optional)")
            if st.form_submit_button("Add to library", use_container_width=True):
                if not r_title.strip():
                    st.warning("Enter a title.")
                else:
                    new = pd.DataFrame([[int(r_sem), r_code.strip(), r_title.strip(), r_type, r_year.strip(), r_link.strip(), r_note]],
                                       columns=DEFAULTS["library"])
                    save_and_rerun("library", pd.concat([data["library"], new], ignore_index=True), "Resource added")
    with st.expander("✏️ Edit or delete a resource"):
        row_manager("library", lambda r: f"{r['title']} · {r['resource_type']}", "lib")
    with st.expander("✏️ Edit library"):
        table_editor("library", "lib")

elif page == "Ask Degree AI":
    hero("🤖", "Ask Degree AI", "Fast answers from your records, with Gemini for everything else.", tag="AI Assistant")
    SAFE_REPLY = "I cannot verify that from the current Degree OS data."
    st.session_state.setdefault("degree_ai_messages", [])

    def get_column(df, names):
        for name in names:
            if name in df.columns:
                return name
        return None

    def get_date_series(df):
        if "date_parsed" in df.columns:
            return pd.to_datetime(df["date_parsed"], errors="coerce")
        col = get_column(df, ["date", "assessment_date", "event_date", "target_date", "due_date"])
        return pd.to_datetime(df[col], errors="coerce") if col else pd.Series(pd.NaT, index=df.index)

    def local_degree_answer(question):
        q = question.lower().strip()

        if any(w in q for w in ["official cgpa", "cgpa formula", "sgpa formula", "university regulation",
                                "official grading", "eligibility criteria", "official passing marks"]):
            return SAFE_REPLY

        if "current semester" in q:
            if sem.empty:
                return SAFE_REPLY
            current = sem[sem["status"].astype(str).str.lower().eq("in progress")]
            if not current.empty:
                return f"Your current semester is Semester {current.iloc[0]['semester']}."
            return f"Your recorded semester is Semester {sem.iloc[0]['semester']}."

        if "incomplete" in q or "pending courses" in q:
            if courses.empty:
                return "No course records are available."
            name_col = get_column(courses, ["course_name", "course_code", "name", "title"])
            if not name_col:
                return SAFE_REPLY
            inc = courses[~courses["status"].astype(str).str.lower().isin(DONE)]
            if inc.empty:
                return "All recorded courses are marked completed."
            return "Incomplete courses:\n\n" + "\n".join(f"- {r[name_col]} ({r['status']})" for _, r in inc.iterrows())

        if "attendance" in q or "shortage" in q:
            if attendance.empty:
                return "No attendance records are available."
            lines = []
            for _, r in attendance.iterrows():
                pct, need, skip = att_stats(r["attended_classes"], r["total_classes"], r["min_required"])
                if r["total_classes"] > 0 and pct < r["min_required"]:
                    lines.append(f"- **{r['course_code']}**: {pct:.1f}% — attend the next {need} classes in a row to reach {r['min_required']:g}%")
            if "shortage" in q:
                return "Subjects with attendance shortage:\n\n" + "\n".join(lines) if lines else "No subject is below its minimum attendance."
            overall = attendance["attended_classes"].sum() / attendance["total_classes"].sum() * 100 if attendance["total_classes"].sum() else 0
            return f"Your overall attendance is {overall:.1f}%." + ("\n\nShortages:\n\n" + "\n".join(lines) if lines else "\n\nNo subject is below its minimum.")

        if "assignment" in q:
            if assignments.empty:
                return "No assignment records are available."
            pend = assignments[~assignments["status"].astype(str).str.lower().isin(DONE)].sort_values("due_parsed", na_position="last")
            if pend.empty:
                return "All recorded assignments are completed."
            return "Pending assignments:\n\n" + "\n".join(
                f"- {r['title']} ({r['course_code']}) — due {r['due_parsed']:%d %b %Y}, {str(r['priority']).lower()} priority"
                if pd.notna(r["due_parsed"]) else f"- {r['title']} ({r['course_code']})" for _, r in pend.iterrows())

        if "assessment" in q or "exam" in q or "test" in q:
            if assessments.empty:
                return "No assessment records are available."
            up = assessments.copy()
            up["_date"] = get_date_series(assessments)
            up = up[up["_date"].notna() & (up["_date"].dt.date >= date.today())].sort_values("_date")
            if up.empty:
                return "No upcoming assessment is recorded."
            r = up.iloc[0]
            return (f"Your next assessment is {r['assessment_type']} on {r['_date'].date()}.\n"
                    f"Course: {r['course_code']}")

        if "holiday" in q or "leave" in q:
            if calendar.empty:
                return "No calendar records are available."
            up = calendar.copy()
            up["_date"] = get_date_series(calendar)
            up = up[up["_date"].notna() & (up["_date"].dt.date >= date.today())]
            up = up[up["event_type"].astype(str).str.lower().str.contains("holiday|leave", na=False)].sort_values("_date")
            if up.empty:
                return "No upcoming holiday or leave is recorded."
            r = up.iloc[0]
            return f"Next recorded event: {r['title']}\nDate: {r['_date'].date()}"

        if "checklist" in q or "pending task" in q or "tasks" in q:
            if plan.empty:
                return "Your checklist has no recorded tasks."
            pend = plan[~plan["status"].astype(str).str.lower().isin(DONE)]
            if pend.empty:
                return "All recorded checklist tasks are completed."
            return "Your pending tasks:\n\n" + "\n".join(f"- {i}" for i in pend["item"].astype(str))

        if "syllabus" in q:
            m = re.search(r"semester\s*(\d+)", q)
            if not m:
                return "Please specify a semester number.\n\nExample: **Show my Semester 3 syllabus.**"
            n = int(m.group(1))
            if courses.empty:
                return SAFE_REPLY
            sel = courses[pd.to_numeric(courses["semester"], errors="coerce") == n]
            if sel.empty:
                return f"No course records found for Semester {n}."
            out = f"## 📚 Semester {n} Syllabus\n\n**Total courses:** {len(sel)}\n\n"
            for idx, (_, r) in enumerate(sel.iterrows(), start=1):
                out += f"### {idx}. {r['course_name']}\n\n**Course code:** {r['course_code']}  \n**Status:** {r['status']}\n\n"
                if pd.notna(r["syllabus"]):
                    out += f"**Syllabus / Topics:**\n\n{r['syllabus']}\n\n"
                out += "---\n\n"
            return out

        if "progress" in q and ("semester" in q or "degree" in q):
            if sem.empty:
                return SAFE_REPLY
            done_c, total_c = sem["completed_credits"].sum(), sem["total_credits"].sum()
            pct = done_c / total_c * 100 if total_c else 0
            out = (f"## 🎓 Degree Progress\n\n**Completed credits:** {done_c:g}\n\n**Total credits:** {total_c:g}\n\n"
                   f"**Overall progress:** {pct:.1f}%\n\n### Semester-wise Progress\n\n"
                   "| Semester | Completed | Total | Progress |\n|---|---:|---:|---:|\n")
            for _, r in sem.iterrows():
                p = r["completed_credits"] / r["total_credits"] * 100 if r["total_credits"] else 0
                out += f"| Semester {r['semester']} | {r['completed_credits']:g} | {r['total_credits']:g} | {p:.1f}% |\n"
            return out

        return None


    for m in st.session_state.degree_ai_messages:
        with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🤖"):
            st.markdown(m["content"])

    st.subheader("✨ Try asking")
    suggestions = ["Which courses are incomplete?", "What is my next internal assessment?", "When is my next holiday?",
                   "Show my Semester 3 syllabus.", "What tasks are pending in my checklist?", "Show my semester progress.",
                   "Which subjects have attendance shortage?", "Which assignments are pending?"]
    sug_cols = st.columns(3)
    for i, s in enumerate(suggestions):
        if sug_cols[i % 3].button(s, key=f"degree_suggestion_{i}", use_container_width=True):
            st.session_state.degree_ai_question = s

    question = st.chat_input("Ask anything about your engineering degree...")
    user_question = st.session_state.pop("degree_ai_question", None) or question

    if user_question:
        st.session_state.degree_ai_messages.append({"role": "user", "content": user_question})
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(user_question)

        answer = local_degree_answer(user_question)
        if answer is None:
            ql = user_question.lower()
            if "attendance" in ql:
                relevant = {"attendance": attendance}
            elif "assignment" in ql:
                relevant = {"assignments": assignments}
            elif any(w in ql for w in ["course", "syllabus"]):
                relevant = {"courses": courses, "semesters": sem}
            elif any(w in ql for w in ["assessment", "exam", "test"]):
                relevant = {"assessments": assessments}
            elif any(w in ql for w in ["holiday", "leave"]):
                relevant = {"calendar": calendar}
            elif any(w in ql for w in ["score", "mark", "grade"]):
                relevant = {"scores": scores}
            elif any(w in ql for w in ["task", "checklist", "pending"]):
                relevant = {"plan": plan}
            else:
                relevant = {"semesters": sem, "courses": courses, "calendar": calendar,
                            "assessments": assessments, "scores": scores, "plan": plan,
                            "attendance": attendance, "assignments": assignments}

            parts = []
            for name, df in relevant.items():
                if df.empty:
                    parts.append(f"{name.upper()}: No records.")
                else:
                    compact = df.drop(columns=["date_parsed", "score_num", "max_num", "due_parsed"], errors="ignore").head(30)
                    parts.append(f"{name.upper()}:\n" + compact.to_csv(index=False))
            academic_context = "\n\n".join(parts)

            api_key = st.secrets.get("GEMINI_API_KEY", "")
            if api_key:
                try:
                    client = get_gemini_client(api_key)
                    prompt = f"""
You are SR EduSphere Degree AI, an intelligent general-purpose AI assistant for an engineering student.
You can answer questions about engineering subjects, programming, operating systems, mathematics,
computer science, science and technology, general knowledge, college and academic topics,
explanations and problem solving, and other general questions.
Answer clearly, accurately and helpfully.
Use the saved academic records when relevant. Never invent the student's personal academic information.
If the question is unrelated to academic records, answer it normally using your general knowledge.

SAVED ACADEMIC DATA:
{academic_context}

STUDENT QUESTION:
{user_question}
"""
                    with st.spinner("SR EduSphere AI is preparing your answer..."):
                        response = client.models.generate_content(model="gemini-3.1-flash", contents=prompt)
                    answer = response.text or None
                except Exception:
                    logger.exception("Degree AI request failed")
                    answer = None

            if not answer:
                fb = [f"### {n.title()}\n\n" + d.head(30).to_string(index=False) for n, d in relevant.items() if not d.empty]
                if fb:
                    answer = ("## Saved Academic Data\n\nSR EduSphere AI is temporarily unavailable. "
                              "Here is the information from your saved records:\n\n" + "\n\n".join(fb))
                else:
                    answer = ("SR EduSphere AI is temporarily unavailable. "
                              "No matching saved academic records were found. Please try again later.")
        st.session_state.degree_ai_messages.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(answer)

elif page == "Data Admin":
    hero("🛠️", "Data Admin", "Edit any dataset directly — changes sync to Supabase.", tag="Admin")
    labels = {"semesters": "🗺️ Semesters", "courses": "📚 Courses", "calendar": "📅 Calendar",
              "assessments": "📝 Assessments", "scores": "🏆 Scores", "plan": "✅ Plan",
              "attendance": "🎯 Attendance", "assignments": "🗒️ Assignments", "library": "📖 Library"}
    for tab, (name, label) in zip(st.tabs(list(labels.values())), labels.items()):
        with tab:
            table_editor(name, f"admin_{name}")

st.divider()
st.caption("Engineering Degree OS prototype • Verify official dates, syllabus, credits and grading rules with your institution.")