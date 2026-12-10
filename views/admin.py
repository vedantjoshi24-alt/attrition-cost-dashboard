import secrets
import pandas as pd
import streamlit as st
import db
import ui

me = db.get_user(st.session_state["user"]["email"])
if not me or me["role"] != "admin":
    st.error("Admins only."); st.stop()

ui.header("Admin console", "Approve people, manage access and export what the pilot collects.", "Administration", "office")
if db.engine().dialect.name == "postgresql":
    st.success("Storage: online Postgres database. Data is kept across restarts.")
else:
    st.error("Storage: temporary local file. Accounts and saved data will be LOST on restart. Set DATABASE_URL on the host.")
c = db.counts()
k = st.columns(5)
for col, (label, key) in zip(k, [("Users", "users"), ("Waiting approval", "pending"), ("Sign-ins", "logins"),
                                 ("Saved figures", "submissions"), ("Feedback", "feedback")]):
    col.metric(label, c[key])

t_users, t_sub, t_fb, t_add = st.tabs(["Users", "Saved figures", "Feedback", "Add user"])
with t_users:
    us = pd.DataFrame(db.all_users())
    pending = us[~us["approved"].astype(bool)] if not us.empty else us
    ui.section(f"Access requests ({len(pending)})", "Approve to let them sign in")
    if pending.empty:
        st.caption("No one is waiting.")
    for r in pending.itertuples():
        c1, c2, c3 = st.columns([4, 1, 1])
        c1.write(f"**{r.name}** · {r.email} · {r.organisation or ''}")
        if c2.button("Approve", key=f"ap{r.id}", type="primary"):
            db.set_user(int(r.id), approved=True, active=True); st.rerun()
        if c3.button("Reject", key=f"rj{r.id}"):
            db.set_user(int(r.id), active=False, approved=True); st.rerun()
    ui.section("All users")
    st.dataframe(us, hide_index=True)
    others = us[us["id"] != me["id"]] if not us.empty else us
    who = st.selectbox("Manage a user", others["email"] if not others.empty else [], index=None)
    if who:
        uid = int(others.loc[others["email"] == who, "id"].iloc[0])
        row = others[others["id"] == uid].iloc[0]
        b1, b2, b3 = st.columns(3)
        if b1.button("Disable" if row["active"] else "Enable"):
            db.set_user(uid, active=not bool(row["active"])); st.rerun()
        if b2.button("Make user" if row["role"] == "admin" else "Make admin"):
            db.set_user(uid, role="user" if row["role"] == "admin" else "admin"); st.rerun()
        if b3.button("Reset password"):
            tmp = secrets.token_urlsafe(9); db.set_user(uid, pw_hash=db.hash_pw(tmp))
            st.code(tmp); st.caption("Share it privately and ask them to change it under My account.")

for tab, rows, name in ((t_sub, db.submissions_table(), "saved_figures"), (t_fb, db.feedback_table(), "feedback")):
    with tab:
        df = pd.DataFrame(rows)
        if df.empty:
            st.info("Nothing yet.")
        else:
            show = df.drop(columns=[c for c in ("team",) if c in df.columns])
            st.dataframe(show, hide_index=True)
            st.download_button("Download CSV", df.to_csv(index=False).encode(), f"{name}.csv", "text/csv", key=name)

with t_add:
    with st.form("add", clear_on_submit=True):
        name = st.text_input("Name"); email = st.text_input("Email"); org = st.text_input("Organisation")
        role = st.radio("Role", ["user", "admin"], horizontal=True)
        if st.form_submit_button("Create approved user"):
            if not (name and email):
                st.error("Name and email are required.")
            elif db.get_user(email):
                st.error("That email already exists.")
            else:
                tmp = secrets.token_urlsafe(9)
                db.create_user(email, name, org, tmp)
                u = db.get_user(email); db.set_user(u["id"], approved=True, role=role)
                st.success("User created. Temporary password:"); st.code(tmp)

ui.footer()
