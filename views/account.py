import streamlit as st
import db

st.title("My account")
u = db.get_user(st.session_state["user"]["email"])
st.write(f"**{u['name']}** · {u['email']} · {u['organisation'] or ''}")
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
