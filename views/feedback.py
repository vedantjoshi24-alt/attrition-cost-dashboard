import streamlit as st
import db
import ui

ui.header("Tell us what worked, and what didn't", "Five minutes of your feedback decides what we build next. Every answer is optional.", "Pilot feedback", "feedback", chips=("≈ 5 minutes", "Anonymous in research", "Shapes the next version"))
with st.form("fb", clear_on_submit=True):
    hard = st.text_input("Was any input hard to answer? Which one?")
    believable = st.radio("Does the cost per leaver feel believable?", ["Too low", "About right", "Too high", "Not sure"],
                          horizontal=True, index=None)
    useful_screen = st.selectbox("Which screen was most useful?", ["Where the money goes", "How sure are we?",
                                 "Is retention worth it?", "Risk signals (demo)", "Assumptions"], index=None)
    useful = st.slider("How useful is this tool overall? (1 = not at all, 5 = very)", 1, 5, 3)
    decision = st.text_area("Would it change any decision you make? How?")
    pay = st.radio("Would you pay for a tool like this?", ["No", "Maybe", "Yes"], horizontal=True, index=None)
    price = st.text_input("If yes or maybe, roughly how much, and monthly or one-off?")
    upload = st.radio("Would you upload anonymised HR data to it?", ["No", "Only totals", "Yes"], horizontal=True, index=None)
    other = st.text_area("Anything else?")
    if st.form_submit_button("Send feedback  →", type="primary"):
        db.save_feedback(st.session_state["user"]["id"], dict(hard_input=hard, believable=believable,
                         most_useful=useful_screen, usefulness=useful, decision=decision, would_pay=pay,
                         price=price, would_upload=upload, other=other))
        st.success("Thank you, your feedback is saved."); st.balloons()

ui.footer()
