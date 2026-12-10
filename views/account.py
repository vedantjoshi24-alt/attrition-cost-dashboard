import streamlit as st
import db
import ui

ui.header("My account", "Your profile and password.", "Account", "office")
u = db.get_user(st.session_state["user"]["email"])
c = st.columns(3)
c[0].metric("Name", u["name"]); c[1].metric("Email", u["email"]); c[2].metric("Organisation", u["organisation"] or "—")
ui.section("Change password")
with st.form("pw", clear_on_submit=True):
    old = st.text_input("Current password", type="password")
    new = st.text_input("New password (at least 8 characters)", type="password")
    new2 = st.text_input("Repeat new password", type="password")
    if st.form_submit_button("Change password"):
        if not db.check_pw(old, u["pw_hash"]):
            st.error("Current password is wrong.")
        elif len(new) < 8 or new != new2:
            st.error("New passwords must match and be at least 8 characters.")
        else:
            db.set_user(u["id"], pw_hash=db.hash_pw(new)); st.success("Password changed.")

ui.footer()
