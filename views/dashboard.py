import io, json, pathlib
import altair as alt
import numpy as np, pandas as pd
import streamlit as st
import cost_engine as ce
import db

HERE = pathlib.Path(__file__).parents[1]
BLUE = "#2f5d8a"


def inr(v):
    sign, v = ("-" if v < 0 else ""), abs(float(v))
    if v >= 1e7: return f"{sign}₹{v/1e7:.2f} Cr"
    if v >= 1e5: return f"{sign}₹{v/1e5:.2f} L"
    return f"{sign}₹{v:,.0f}"


def bars(df, x, y, title):
    return alt.Chart(df, title=title).mark_bar(color=BLUE).encode(
        x=alt.X(x, sort=None, axis=alt.Axis(labelAngle=0), title=None), y=alt.Y(y), tooltip=list(df.columns))


st.title("What does attrition really cost you?")
st.caption("Enter your own figures. Defaults are assumptions, not market benchmarks. Nothing is saved.")

st.subheader("Your team")
start = pd.DataFrame([
    ["Engineering", "Professional", 18, 3, 1_200_000], ["Sales / BD", "Professional", 8, 2, 800_000],
    ["Operations / Support", "Operational", 10, 1, 400_000], ["Design / Product", "Professional", 3, 0, 1_100_000],
    ["Leadership", "Managerial", 4, 0, 2_500_000]],
    columns=["Role", "Level", "People", "Left in last year", "Average CTC (₹)"])
team = st.data_editor(start, hide_index=True, num_rows="dynamic", column_config={
    "Level": st.column_config.SelectboxColumn(options=list(ce.LEVELS), required=True)}).dropna()
with st.sidebar:
    st.header("Hiring")
    fill = st.number_input("Days to fill a role (working days)", 0, 250, 45)
    notice = st.number_input("Notice period served (working days)", 0, 120, 30)
    hr_rate = st.number_input("HR cost per hour (₹)", 0, 20000, 600, 50)
    mgr_rate = st.number_input("Manager cost per hour (₹)", 0, 20000, 1200, 50)
    with st.expander("Productivity assumptions"):
        M = st.slider("Value of work ÷ cost of person", 1.0, 2.0, 1.5, 0.1)
        p0 = st.slider("Productivity in week 1 (%)", 10, 90, 50, 5) / 100
        speed = st.slider("Ramp-up length vs default (%)", 50, 150, 100, 5) / 100
        joining = st.number_input("Joining bonus, buyout, referral per hire (₹)", 0, 5_000_000, 0, 5000)

team = team[(team["People"] > 0) & (team["Average CTC (₹)"] > 0)]
if team.empty:
    st.info("Add at least one role with people and pay.")
    st.stop()
fixed = dict(time_to_fill=fill, notice=notice, M=M, p0=p0, joining_costs=joining)


def evaluate(**changes):
    """One row per role: component costs per leaver plus annual totals."""
    sp = changes.pop("speed", speed)
    over = {**fixed, **changes}
    rows = []
    for r in team.itertuples(index=False):
        role, level, people, left, ctc = r
        c = ce.inr_components(ctc, level, hr_rate=hr_rate, mgr_rate=mgr_rate,
                              weeks=ce.inr_params(level)["weeks"] * sp, **over)
        per = sum(c.values())
        rows.append({"Role": role, "Level": level, "People": people, "Leavers": left,
                     **{k: float(v) for k, v in c.items()}, "Per leaver": float(per), "Annual": float(per * left)})
    return pd.DataFrame(rows)


res = evaluate()
people, leavers, annual = res["People"].sum(), res["Leavers"].sum(), res["Annual"].sum()
payroll = (team["People"] * team["Average CTC (₹)"]).sum()
per_leaver = annual / leavers if leavers else (res["Per leaver"] * res["People"]).sum() / people

k = st.columns(4)
k[0].metric("Annual attrition cost", inr(annual))
k[1].metric("Average cost per leaver", inr(per_leaver))
k[2].metric("Share of payroll", f"{annual/payroll:.1%}")
k[3].metric("Attrition rate", f"{leavers/people:.1%}", help=f"{int(leavers)} of {int(people)} people left")

t1, t2, t3, t4, t5 = st.tabs(["Where the money goes", "How sure are we?", "Is retention worth it?",
                              "Risk signals (demo)", "Assumptions"])
comp = [c for c in res.columns if c.startswith("C")]

with t1:
    weight = res["Leavers"] if leavers else res["People"]
    avg = pd.DataFrame({"Component": comp, "₹ per leaver": [(res[c] * weight).sum() / weight.sum() for c in comp]})
    st.altair_chart(bars(avg, "Component", "₹ per leaver", "Average leaver, by component"), width="stretch")
    st.dataframe(res.style.format({c: inr for c in comp + ["Per leaver", "Annual"]}), hide_index=True)
    st.caption("Lost knowledge, client relationships and morale are real but not counted.")

with t2:
    @st.cache_data
    def simulate(team_json, fill, notice, M, p0, joining, speed):
        total = 0
        for r in pd.read_json(io.StringIO(team_json)).itertuples(index=False):
            if r[3]:
                total = total + r[3] * ce.monte_carlo(r[4], r[1], time_to_fill=fill, notice=notice,
                                                      joining_costs=joining)
        return total
    sim = simulate(team.to_json(), fill, notice, M, p0, joining, speed)
    if np.ndim(sim):
        lo, mid, hi = np.percentile(sim, [10, 50, 90])
        c = st.columns(3)
        c[0].metric("Cautious (P10)", inr(lo)); c[1].metric("Middle (P50)", inr(mid)); c[2].metric("High (P90)", inr(hi))
        st.caption("10,000 draws over the uncertain inputs. Your days-to-fill and notice period are held fixed. "
                   "Productivity inputs are varied around the defaults, not your slider values. HR and manager rates are the defaults.")
        counts, edges = np.histogram(sim, 30)
        h = pd.DataFrame({"Annual cost (₹ lakh)": (edges[:-1] / 1e5).round(1), "Draws": counts})
        st.altair_chart(bars(h, "Annual cost (₹ lakh):O", "Draws", "Spread of annual cost"), width="stretch")
    swings = []
    for label, a, b in [("Value of work", {"M": 1}, {"M": 2}), ("Week-1 productivity", {"p0": .6}, {"p0": .3}),
                        ("Ramp-up length ±40%", {"speed": speed * .6}, {"speed": speed * 1.4}),
                        ("Days to fill ±50%", {"time_to_fill": fill * .5}, {"time_to_fill": fill * 1.5}),
                        ("Notice period ±50%", {"notice": notice * 1.5}, {"notice": notice * .5})]:
        x, y = evaluate(**a)["Annual"].sum(), evaluate(**b)["Annual"].sum()
        swings.append({"Input": label, "Low": x, "High": y, "Swing (₹)": abs(y - x)})
    sw = pd.DataFrame(swings).sort_values("Swing (₹)", ascending=False)
    st.altair_chart(alt.Chart(sw, title="Measure these first").mark_bar(color=BLUE).encode(
        y=alt.Y("Input", sort=None, title=None), x="Swing (₹)", tooltip=list(sw.columns)), width="stretch")

with t3:
    a, b = st.columns(2)
    spend = a.number_input("Retention programme: ₹ per employee per year", 0, 500_000, 5000, 500)
    target = b.slider("Attrition fall you hope for (percentage points)", 0.0, 20.0, 3.0, 0.5)
    cost = spend * people
    need = ce.break_even_points(spend, per_leaver)
    saved = min(target, leavers / people * 100) / 100 * people * per_leaver
    c = st.columns(4)
    c[0].metric("Break-even fall needed", f"{need:.2f} points")
    c[1].metric("Programme cost", inr(cost))
    c[2].metric("Cost avoided if achieved", inr(saved))
    c[3].metric("Payback", f"{cost/saved*12:.1f} months" if saved else "never")
    st.caption("These are thresholds and what-ifs, not predictions that a programme will work.")
    st.subheader("What if")
    sc = pd.DataFrame({"Scenario": ["Today", "Hire 10 days faster", "Onboarding 25% faster"],
                       "Annual cost": [annual, evaluate(time_to_fill=max(0, fill - 10))["Annual"].sum(),
                                       evaluate(speed=speed * .75)["Annual"].sum()]})
    sc["Saving"] = annual - sc["Annual cost"]
    st.dataframe(sc.style.format({"Annual cost": inr, "Saving": inr}), hide_index=True)

with t4:
    st.warning("The model below is trained on IBM's FICTIONAL data. It shows a method; it says nothing about your "
               "company. Results are for groups only.")
    m = json.loads((HERE / "data" / "metrics.json").read_text())
    st.dataframe(pd.DataFrame(m["models"]).T[["roc_auc", "pr_auc", "recall", "precision", "accuracy"]]
                 .astype(float).round(3))
    d = pd.DataFrame(m["drivers"].items(), columns=["Factor", "Effect on log-odds"])
    st.altair_chart(alt.Chart(d, title="Factors most linked to leaving (not causes)").mark_bar(color=BLUE).encode(
        y=alt.Y("Factor", sort=None, title=None), x="Effect on log-odds"), width="stretch")
    g = pd.DataFrame(m["predicted_by_department"]).rename(columns={
        "d": "Department", "headcount": "People", "risk": "Predicted attrition",
        "cost_per_leaver": "Cost per leaver (USD)", "expected_loss": "Money at risk (USD)"})
    st.subheader("Money at risk (fictional company)")
    st.dataframe(g.style.format({"Predicted attrition": "{:.1%}", "Cost per leaver (USD)": "${:,.0f}",
                                 "Money at risk (USD)": "${:,.0f}"}), hide_index=True)
    st.subheader("Your own data (group rates only)")
    up = st.file_uploader("CSV with columns: team, left (Yes/No). No names or IDs.", type="csv")
    if up:
        df = pd.read_csv(up)
        df.columns = [c.strip().lower() for c in df.columns]
        if not {"team", "left"} <= set(df.columns):
            st.error("The file needs 'team' and 'left' columns.")
        else:
            df["gone"] = df["left"].astype(str).str.strip().str.lower().isin(["yes", "1", "true"])
            gr = df.groupby("team")["gone"].agg(People="size", Left="sum", Rate="mean").reset_index()
            st.dataframe(gr[gr["People"] >= 10].style.format({"Rate": "{:.1%}"}), hide_index=True)
            st.caption("Teams with fewer than 10 people are hidden. With under 200 records or 30 leavers, "
                       "no model should be fitted; this screen shows observed rates only.")

with t5:
    st.write("Rupee defaults (low-cost / base / high-cost). All are assumptions; time to fill and notice "
             "in the sidebar replace the defaults.")
    rows = []
    for lv in ce.LEVELS:
        cols = [ce.inr_params(lv, c) for c in ce.CASES]
        rows += [{"Level": lv, "Input": key, "Low": cols[0][key], "Base": cols[1][key], "High": cols[2][key],
                  "Evidence": "Assumption"} for key in ce.BY_LEVEL[lv]]
    st.dataframe(pd.DataFrame(rows), hide_index=True)


def pdf():
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
    f = lambda v: inr(v).replace("₹", "Rs ")
    s, buf = getSampleStyleSheet(), io.BytesIO()
    table = [["Role", "Leavers", "Per leaver", "Annual"]] + [
        [row["Role"], int(row["Leavers"]), f(row["Per leaver"]), f(row["Annual"])] for _, row in res.iterrows()]
    SimpleDocTemplate(buf).build([
        Paragraph("Attrition cost summary", s["Title"]),
        Paragraph(f"Annual cost: {f(annual)} ({annual/payroll:.1%} of payroll). Leavers: {int(leavers)} of "
                  f"{int(people)}. Average cost per leaver: {f(per_leaver)}.", s["Normal"]), Spacer(1, 12),
        Table(table, style=[("GRID", (0, 0), (-1, -1), .5, "grey")]), Spacer(1, 12),
        Paragraph("Estimates based on stated assumptions. Unquantified costs are excluded.", s["Italic"])])
    return buf.getvalue()


st.download_button("Download one-page summary (PDF)", pdf(), "attrition_summary.pdf", "application/pdf")


st.divider()
st.subheader("Share these figures with the project team")
st.caption("Optional. Saves only the totals and inputs shown on this page, linked to your account. "
           "Do not enter employee names or personal data.")
with st.form("save"):
    company = st.text_input("Company or team name (optional)")
    note = st.text_area("Anything we should know about these numbers? (optional)")
    ok = st.checkbox("I agree that these figures can be used, without my company's name, for research on attrition cost.")
    if st.form_submit_button("Save figures"):
        if not ok:
            st.error("Please tick the consent box to save.")
        else:
            db.save_submission(st.session_state["user"]["id"], dict(
                company=company, note=note, team=team.to_dict("records"), days_to_fill=fill, notice=notice,
                hr_rate=hr_rate, mgr_rate=mgr_rate, M=M, p0=p0, ramp_speed=speed, joining=joining,
                annual_cost=float(annual), per_leaver=float(per_leaver), payroll=float(payroll),
                people=int(people), leavers=int(leavers)))
            st.success("Saved. Thank you.")
