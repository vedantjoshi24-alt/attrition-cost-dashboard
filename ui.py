"""Shared look and feel: theme CSS, page headers and the sign-in hero."""
import datetime as dt
from zoneinfo import ZoneInfo
import streamlit as st

NAVY, TEAL, AMBER, INK = "#0b2545", "#0e9f8e", "#f2a541", "#13315c"
PALETTE = ["#60a5fa", "#38bdf8", "#14b8a6", "#a78bfa", "#f2a541"]
BRIGHT = "#60a5fa"
MODES = {
    "dark": dict(BG="#0a1120", CARD="#111b2f", CARD2="#13203a", LINE="#1f2c46", TEXT="#e6edf7", MUTED="#93a3bb",
                 HEAD="#f2f6fc", SHC="0,0,0", INPUT="#141f36"),
    "light": dict(BG="#f6f8fb", CARD="#ffffff", CARD2="#ffffff", LINE="#e3e9f1", TEXT="#1e293b", MUTED="#5b6b82",
                  HEAD="#0b2545", SHC="11,37,69", INPUT="#eef2f7"),
}


def dark():
    return st.session_state.get("dark", True)


def tok(k):
    return MODES["dark" if dark() else "light"][k]
IMG = {
    "login": "https://images.unsplash.com/photo-1522071820081-009f0129c71c?w=1600&q=80",
    "dashboard": "https://images.unsplash.com/photo-1551434678-e076c223a692?w=1800&q=80",
    "feedback": "https://images.unsplash.com/photo-1600880292203-757bb62b4baf?w=1800&q=80",
    "office": "https://images.unsplash.com/photo-1497366216548-37526070297c?w=1800&q=80",
}

def _base_css(BG, CARD, CARD2, LINE, TEXT, MUTED, HEAD, SHC, INPUT):
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, button, input, textarea, select {{ font-family: 'Inter', system-ui, sans-serif !important; }}
[data-testid="stAppViewContainer"] {{ background: radial-gradient(1100px 600px at 100% -10%, rgba(20,184,166,.13) 0%, transparent 60%),
    radial-gradient(900px 500px at -10% 110%, rgba(242,165,65,.08) 0%, transparent 55%), {BG}; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stMainBlockContainer"] {{ padding-top: 2.2rem; max-width: 1280px; }}
h1, h2, h3 {{ color: {HEAD}; letter-spacing: -0.02em; }}
@keyframes rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes shimmer {{ 0% {{ background-position: 0% 50%; }} 100% {{ background-position: 200% 50%; }} }}
@keyframes float {{ 0%,100% {{ transform: translateY(0) }} 50% {{ transform: translateY(-14px) }} }}
@keyframes pulse {{ 0%,100% {{ box-shadow: 0 0 0 0 rgba(14,159,142,.45) }} 70% {{ box-shadow: 0 0 0 10px rgba(14,159,142,0) }} }}
[data-testid="stVerticalBlock"] > div {{ animation: rise .55s ease both; }}

/* sidebar */
[data-testid="stSidebar"] {{ background: linear-gradient(180deg, #070d1a 0%, #0c1a33 100%); border-right: 1px solid {LINE}; }}
[data-testid="stSidebar"] * {{ color: #e8eef6 !important; }}
[data-testid="stSidebarNav"] a {{ border-radius: 10px; margin: 2px 0; transition: background .2s; }}
[data-testid="stSidebarNav"] a:hover {{ background: rgba(255,255,255,.10); }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: rgba(20,184,166,.22); box-shadow: inset 3px 0 0 {TEAL}; }}
[data-testid="stSidebar"] [data-testid="stExpander"] {{ border-color: rgba(255,255,255,.2); }}
[data-testid="stSidebar"] .stButton button {{ background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.3); }}

/* buttons */
.stButton button, .stDownloadButton button, [data-testid="stFormSubmitButton"] button {{
  border-radius: 12px; font-weight: 600; padding: .55rem 1.2rem; transition: transform .15s, box-shadow .2s, background .3s; }}
.stButton button:hover, .stDownloadButton button:hover, [data-testid="stFormSubmitButton"] button:hover {{
  transform: translateY(-1px); box-shadow: 0 8px 22px rgba(20,184,166,.22); }}
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {{
  background: linear-gradient(110deg, #0f766e, {TEAL}, #22d3ee, {TEAL}, #0f766e) !important; background-size: 200% 100% !important;
  border: none !important; color: white !important; }}
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover {{ animation: shimmer 1.6s linear infinite; }}

/* inputs */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {{ border-radius: 12px !important; transition: box-shadow .2s, border-color .2s; }}
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within {{ box-shadow: 0 0 0 3px rgba(14,159,142,.22); border-color: {TEAL} !important; }}

/* cards */
[data-testid="stMetric"] {{ background: linear-gradient(160deg, {CARD2}, {CARD}); border-radius: 16px; padding: 18px 20px 14px; border: 1px solid {LINE};
  box-shadow: 0 10px 26px rgba({SHC},.35); position: relative; overflow: hidden; transition: transform .2s, box-shadow .2s; }}
[data-testid="stMetric"]::before {{ content: ""; position: absolute; inset: 0 0 auto 0; height: 3px; background: linear-gradient(90deg, {BRIGHT}, {TEAL}, {AMBER}); }}
[data-testid="stMetric"]:hover {{ transform: translateY(-3px); border-color: rgba(20,184,166,.5); box-shadow: 0 16px 34px rgba(20,184,166,.14); }}
[data-testid="stMetricLabel"] p {{ color: {MUTED} !important; font-weight: 600; text-transform: uppercase; font-size: .74rem !important; letter-spacing: .06em; }}
[data-testid="stMetricValue"] {{ color: {HEAD}; font-weight: 800; font-size: clamp(1.4rem, 2.2vw, 2.1rem); }}
[data-testid="stMetricValue"] * {{ white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }}
[data-testid="stForm"] {{ background: {CARD}; border-radius: 18px; border: 1px solid {LINE}; box-shadow: 0 14px 34px rgba({SHC},.35); padding: 1.4rem 1.4rem .6rem; }}
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {{ border-radius: 14px; overflow: hidden; border: 1px solid {LINE}; box-shadow: 0 8px 22px rgba({SHC},.3); }}
[data-testid="stVegaLiteChart"] {{ border-radius: 16px; overflow: hidden; border: 1px solid {LINE}; box-shadow: 0 8px 22px rgba({SHC},.3); }}
[data-testid="stExpander"] {{ border-radius: 14px; }}
[data-testid="stAlert"] {{ border-radius: 14px; }}

/* tabs as pills */
[role="tablist"] {{ gap: 6px; background: {CARD}; padding: 6px; border-radius: 14px; border: 1px solid {LINE}; flex-wrap: wrap; }}
[role="tab"] {{ border-radius: 10px !important; padding: 8px 16px !important; height: auto !important; transition: background .2s; }}
[role="tab"]:hover {{ background: rgba(255,255,255,.06); }}
[role="tab"][aria-selected="true"] {{ background: linear-gradient(120deg, #0f766e, {TEAL}) !important; }}
[role="tab"][aria-selected="true"] * {{ color: white !important; }}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"], [role="tablist"] ~ div[data-baseweb], .react-aria-SelectionIndicator {{ display: none !important; }}

/* page header */
.hero {{ position: relative; border-radius: 22px; overflow: hidden; padding: 34px 36px; margin-bottom: 18px; color: white;
  background: linear-gradient(115deg, rgba(11,37,69,.95) 0%, rgba(19,49,92,.86) 45%, rgba(14,159,142,.55) 100%), var(--img) center/cover; border: 1px solid {LINE}; box-shadow: 0 18px 44px rgba({SHC},.45); }}
.hero h1 {{ color: white; font-family: 'Fraunces', Georgia, serif; font-size: 2.3rem; margin: 6px 0 6px; padding: 0; }}
.hero p {{ color: #d9e4f2; margin: 0; max-width: 720px; font-size: 1.02rem; }}
.hero .eyebrow {{ display: inline-flex; gap: 8px; align-items: center; font-size: .75rem; letter-spacing: .14em; text-transform: uppercase; color: #bfe9e3; font-weight: 700; }}
.hero .dot {{ width: 8px; height: 8px; border-radius: 50%; background: {TEAL}; animation: pulse 2s infinite; }}
.hero .chips {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 16px; }}
.chip {{ background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.25); backdrop-filter: blur(6px); padding: 6px 12px; border-radius: 999px; font-size: .82rem; color: white; }}
.section {{ display: flex; align-items: center; gap: 10px; margin: 26px 0 8px; }}
.section .bar {{ width: 6px; height: 26px; border-radius: 4px; background: linear-gradient({TEAL}, {BRIGHT}); }}
.section .stitle {{ color: {HEAD}; font-weight: 800; font-size: 1.28rem; letter-spacing: -.01em; }}
.section span {{ color: {MUTED}; font-size: .9rem; }}
.foot {{ text-align: center; color: #64748b; font-size: .8rem; margin-top: 40px; }}
@media (max-width: 760px) {{ .hero {{ padding: 24px 20px; }} .hero h1 {{ font-size: 1.7rem; }} }}
</style>
"""

def _login_css(BG, CARD, CARD2, LINE, TEXT, MUTED, HEAD, SHC, INPUT):
    return f"""
<style>
[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], footer {{ display: none !important; }}
[data-testid="stMainBlockContainer"] {{ padding: 1.4rem 2rem 1rem; max-width: 1360px; }}
.login-hero {{ position: relative; min-height: 86vh; border-radius: 28px; overflow: hidden; padding: 46px 44px; color: white;
  display: flex; flex-direction: column; justify-content: space-between;
  background: linear-gradient(150deg, rgba(8,27,52,.96) 0%, rgba(19,49,92,.88) 50%, rgba(14,159,142,.70) 100%), url('{IMG["login"]}') center/cover;
  border: 1px solid {LINE}; box-shadow: 0 30px 70px rgba({SHC},.5); }}
.login-hero .blob {{ position: absolute; border-radius: 50%; filter: blur(40px); opacity: .55; animation: float 9s ease-in-out infinite; }}
.login-hero .b1 {{ width: 260px; height: 260px; background: {TEAL}; right: -60px; top: -40px; }}
.login-hero .b2 {{ width: 200px; height: 200px; background: {AMBER}; left: -50px; bottom: 60px; animation-delay: -4s; opacity: .35; }}
.brand {{ display: flex; align-items: center; gap: 12px; font-weight: 700; font-size: 1.05rem; position: relative; }}
.brand .mark {{ width: 42px; height: 42px; border-radius: 12px; display: grid; place-items: center;
  background: linear-gradient(135deg, {TEAL}, {AMBER}); box-shadow: 0 8px 20px rgba({SHC},.25); }}
.brand small {{ display: block; font-weight: 500; color: #b9c8dc; font-size: .78rem; }}
.login-hero h1 {{ font-family: 'Fraunces', Georgia, serif; color: white; font-size: 2.9rem; line-height: 1.1; margin: 28px 0 14px; padding: 0; position: relative; }}
.login-hero h1 em {{ font-style: normal; background: linear-gradient(90deg, #7ee0d2, {AMBER}); -webkit-background-clip: text; background-clip: text; color: transparent; }}
.login-hero .lead {{ color: #d3deec; font-size: 1.05rem; max-width: 520px; position: relative; }}
.feat {{ display: grid; gap: 12px; margin-top: 26px; position: relative; }}
.feat div {{ display: flex; gap: 12px; align-items: flex-start; background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.16);
  border-radius: 14px; padding: 12px 14px; backdrop-filter: blur(6px); transition: transform .25s, background .25s; animation: rise .6s ease both; }}
.feat div:nth-child(2) {{ animation-delay: .12s; }} .feat div:nth-child(3) {{ animation-delay: .24s; }}
.feat div:hover {{ transform: translateX(6px); background: rgba(255,255,255,.14); }}
.feat b {{ display: block; color: white; }} .feat span {{ color: #c6d3e4; font-size: .9rem; }}
.feat i {{ font-style: normal; font-size: 1.3rem; }}
.stats {{ display: flex; gap: 28px; flex-wrap: wrap; position: relative; margin-top: 26px; }}
.stats div b {{ font-size: 1.7rem; font-weight: 800; display: block; color: white; }}
.stats div span {{ color: #b9c8dc; font-size: .8rem; text-transform: uppercase; letter-spacing: .08em; }}
.welcome h2 {{ font-family: 'Fraunces', Georgia, serif; font-size: 2.1rem; margin: 8vh 0 4px; }}
.welcome h2 {{ color: {HEAD}; }}
.welcome p {{ color: {MUTED}; margin: 0 0 18px; }}
@media (max-width: 900px) {{ .feat, .stats, .login-hero .lead {{ display: none !important; }} .login-hero {{ min-height: auto; padding: 24px 22px; }} .login-hero h1 {{ font-size: 2.1rem; }} .welcome h2 {{ margin-top: 10px; }} }}
</style>
"""


LIGHT_FIX = """<style>
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label, [data-testid="stMain"] [data-testid="stMarkdownContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"], [data-testid="stMain"] [data-testid="stWidgetLabel"] * {{ color: {TEXT}; }}
[data-testid="stMain"] [data-testid="stCaptionContainer"] * {{ color: {MUTED} !important; }}
[data-testid="stMain"] [data-baseweb="input"], [data-testid="stMain"] [data-baseweb="input"] > div, [data-testid="stMain"] [data-baseweb="base-input"],
[data-testid="stMain"] [data-baseweb="textarea"], [data-testid="stMain"] [data-baseweb="select"] > div,
[data-testid="stMain"] [data-testid="stNumberInputContainer"], [data-testid="stMain"] input, [data-testid="stMain"] textarea {{
  background: {INPUT} !important; color: {TEXT} !important; -webkit-text-fill-color: {TEXT}; border-color: {LINE} !important; }}
[data-testid="stMain"] [data-testid="stNumberInputContainer"] button {{ background: {INPUT} !important; color: {TEXT} !important; }}
[data-testid="stMain"] [data-baseweb="select"] * {{ color: {TEXT} !important; }}
[data-testid="stMain"] [data-testid="stDataFrame"], [data-testid="stMain"] [data-testid="stDataEditor"] {{ filter: invert(1) hue-rotate(180deg); border-color: #20160e; }}
[data-testid="stMain"] [data-testid="stExpander"] details {{ background: {CARD}; border-color: {LINE}; }}
[data-testid="stMain"] [data-testid="stExpander"] summary * {{ color: {TEXT} !important; }}
[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] {{ background: {INPUT}; }}
[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] * {{ color: {TEXT}; }}
[data-testid="stMain"] [data-testid="stBaseButton-secondary"], [data-testid="stMain"] [data-testid="stBaseButton-secondaryFormSubmit"] {{
  background: {CARD} !important; color: {TEXT} !important; border-color: {LINE} !important; }}
[data-testid="stMain"] [data-testid="stBaseButton-secondary"] * {{ color: {TEXT} !important; }}
[data-testid="stMain"] [role="tab"] * {{ color: {TEXT}; }}
[data-testid="stMain"] [data-testid="stSliderTickBarMin"], [data-testid="stMain"] [data-testid="stSliderTickBarMax"],
[data-testid="stMain"] [data-testid="stSliderThumbValue"] {{ color: {TEXT}; }}
.hero p, .login-hero p, .login-hero .lead {{ color: #d9e4f2 !important; }}
[data-testid="stMain"] [data-testid^="stBaseButton-primary"] * {{ color: white !important; }}
[data-testid="stMain"] [data-baseweb="input"] {{ border: 1px solid {LINE} !important; }}
[data-testid="stMain"] [data-testid$="RootElement"], [data-testid="stMain"] [data-testid$="RootElement"] > div {{ background: {INPUT} !important; border-color: {LINE} !important; color: {TEXT} !important; }}
[data-testid="stMain"] [data-testid$="RootElement"] button {{ background: {INPUT} !important; color: {MUTED} !important; }}
[data-testid="stMain"] [data-testid$="RootElement"]:focus-within {{ border-color: #0e9f8e !important; box-shadow: 0 0 0 3px rgba(14,159,142,.18); }}
[data-testid="stMain"] [data-baseweb="input"] button {{ background: {INPUT} !important; }}
[data-testid="stMain"] [data-baseweb="input"] button * {{ color: {MUTED} !important; fill: {MUTED} !important; }}
[data-testid="stMain"] [data-testid="stCheckbox"]:has(input[role=switch]):not([data-selected="true"]) label > div:first-of-type {{ background: #cbd5e1 !important; }}
[data-testid="stMain"] [data-testid="stCheckbox"] span, [data-testid="stMain"] [role="radiogroup"] label > div:first-child {{ border-color: {MUTED}; }}
</style>"""


def _css(login=False):
    m = MODES["dark" if dark() else "light"]
    css = _base_css(**m) + (_login_css(**m) if login else "")
    if not dark():
        css += LIGHT_FIX.format(**m)
    return css


def toggle(where):
    key = f"_dark_{where}"
    st.session_state.setdefault("dark", True)
    st.toggle("🌙  Dark mode", value=st.session_state["dark"], key=key,
              on_change=lambda: st.session_state.update(dark=st.session_state[key]))


def theme():
    st.markdown(_css(), unsafe_allow_html=True)


def login_theme():
    st.markdown(_css(login=True), unsafe_allow_html=True)


def login_hero():
    st.markdown("""
<div class="login-hero"><div class="blob b1"></div><div class="blob b2"></div>
 <div>
  <div class="brand"><div class="mark">📉</div><div>Attrition Cost Dashboard<small>IIT Patna · BBA Capstone · Group 45</small></div></div>
  <h1>Every resignation has a price.<br><em>Know yours.</em></h1>
  <p class="lead">Turn your team's numbers into a clear, sourced estimate of what attrition costs, where the money goes, and whether retention spending pays back.</p>
  <div class="feat">
   <div><i>🧩</i><p><b>Five cost components</b><span>Exit, vacancy, hiring, onboarding and ramp-up, never one flat percentage.</span></p></div>
   <div><i>🎯</i><p><b>Break-even in seconds</b><span>See how small a drop in attrition pays for a retention programme.</span></p></div>
   <div><i>🛡️</i><p><b>Private by design</b><span>Totals only. No employee names, no individual risk scores.</span></p></div>
  </div>
 </div>
 <div class="stats"><div><b>5</b><span>cost drivers</span></div><div><b>1-page</b><span>PDF summary</span></div><div><b>₹</b><span>built for Indian start-ups</span></div></div>
</div>""", unsafe_allow_html=True)


def header(title, subtitle, eyebrow, image="dashboard", chips=()):
    chip_html = "".join(f'<span class="chip">{c}</span>' for c in chips)
    st.markdown(f"""<div class="hero" style="--img:url('{IMG[image]}')">
<span class="eyebrow"><span class="dot"></span>{eyebrow}</span><h1>{title}</h1><p>{subtitle}</p>
<div class="chips">{chip_html}</div></div>""", unsafe_allow_html=True)


def section(title, note=""):
    st.markdown(f'<div class="section"><div class="bar"></div><div class="stitle">{title}</div><span>{note}</span></div>', unsafe_allow_html=True)


def footer():
    st.markdown(f'<div class="foot">Attrition Cost Dashboard · IIT Patna BBA Capstone, Group 45 · {dt.date.today().year}</div>',
                unsafe_allow_html=True)


def greeting():
    h = dt.datetime.now(ZoneInfo("Asia/Kolkata")).hour
    return "Good morning" if h < 12 else "Good afternoon" if h < 17 else "Good evening"
