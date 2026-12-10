import html, re, time
import streamlit as st
import db
import ui

st.set_page_config(page_title="Attrition Cost Dashboard", page_icon="📉", layout="wide")
MAX_TRIES, LOCK_SECONDS = 5, 300


def login_screen():
    ui.login_theme()
    hero, _, right = st.columns([1.12, 0.06, 0.9])
    with hero:
        ui.login_hero()
    with right:
        st.markdown('<div class="welcome"><h2>Welcome back</h2><p>Sign in to your workspace, or request access for your start-up.</p></div>',
                    unsafe_allow_html=True)
        t_in, t_up = st.tabs(["🔐  Sign in", "✉️  Request access"])
        with t_in:
            locked = st.session_state.get("locked_until", 0) > time.time()
            with st.form("login"):
                email = st.text_input("Email", placeholder="you@company.com")
                pw = st.text_input("Password", type="password", placeholder="Your password")
                go = st.form_submit_button("Sign in  →", type="primary", disabled=locked, width="stretch")
            if locked:
                st.error("Too many attempts. Try again in a few minutes.")
            elif go:
                u = db.get_user(email) if email else None
                if u and db.check_pw(pw, u["pw_hash"]) and u["active"] and u["approved"]:
                    st.session_state.pop("tries", None)
                    st.session_state["user"] = {k: u[k] for k in ("id", "email", "name", "role", "organisation")}
                    db.log(u["id"], "login")
                    st.rerun()
                elif u and db.check_pw(pw, u["pw_hash"]) and not u["approved"]:
                    st.info("Your account is waiting for approval by the project team.")
                else:
                    st.session_state["tries"] = st.session_state.get("tries", 0) + 1
                    if st.session_state["tries"] >= MAX_TRIES:
                        st.session_state["locked_until"] = time.time() + LOCK_SECONDS
                        st.session_state["tries"] = 0
                    st.error("Wrong email or password, or the account is disabled.")
        with t_up:
            with st.form("signup", clear_on_submit=True):
                a, b = st.columns(2)
                name = a.text_input("Your name", placeholder="Asha Verma")
                org = b.text_input("Company or start-up", placeholder="Acme Labs")
                email = st.text_input("Work email", placeholder="you@company.com")
                a, b = st.columns(2)
                pw = a.text_input("Choose a password (at least 8 characters)", type="password")
                pw2 = b.text_input("Repeat password", type="password")
                agree = st.checkbox("I understand this is a student research pilot and that figures I choose to "
                                    "save may be used, without my company's name, for research.")
                go = st.form_submit_button("Request access  →", type="primary", width="stretch")
            if go:
                if not (name and email and org and pw):
                    st.error("Please fill in every field.")
                elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
                    st.error("Please enter a valid email.")
                elif len(pw) < 8 or pw != pw2:
                    st.error("Passwords must match and be at least 8 characters.")
                elif not agree:
                    st.error("Please tick the box to continue.")
                elif db.get_user(email):
                    st.error("An account with this email already exists.")
                else:
                    db.create_user(email, name, org, pw)
                    st.success("Request sent. You can sign in once the project team approves it.")
        st.markdown('<div class="trust"><span>Encrypted passwords</span><span>Admin-approved access</span><span>No employee names stored</span></div>',
                    unsafe_allow_html=True)


if "user" not in st.session_state:
    login_screen()
    st.stop()

user = st.session_state["user"]
fresh = db.get_user(user["email"])
if not fresh or not fresh["active"] or not fresh["approved"]:
    st.session_state.clear(); st.rerun()

ui.theme()
with st.sidebar:
    st.markdown(f"<div style='padding:6px 4px 2px'><div style='font-size:.75rem;letter-spacing:.12em;text-transform:uppercase;opacity:.7'>Signed in</div>"
                f"<div style='font-weight:700;font-size:1.05rem'>{html.escape(user['name'])}</div><div style='opacity:.7;font-size:.85rem'>{html.escape(user.get('organisation') or '')}</div></div>",
                unsafe_allow_html=True)
    if st.button("Sign out"):
        db.log(user["id"], "logout"); st.session_state.clear(); st.rerun()

pages = [st.Page("views/dashboard.py", title="Dashboard", icon="📊", default=True),
         st.Page("views/feedback.py", title="Pilot feedback", icon="📝"),
         st.Page("views/account.py", title="My account", icon="👤")]
if fresh["role"] == "admin":
    pages.append(st.Page("views/admin.py", title="Admin", icon="🛡️"))
st.navigation(pages).run()
