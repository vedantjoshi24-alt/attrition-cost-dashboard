"""Component cost model (C1-C5). Pure functions, no UI."""
import numpy as np

CASES = ("low", "base", "high")
LEVELS = ("Operational", "Professional", "Managerial")

# (low, base, high). "low"/"high" mean the low-cost and high-cost case.
COMMON = dict(M=(1, 1.5, 2), hr_h=(2, 4, 8), mgr_h=(2, 4, 8), exit_direct=(0, 0, 200),
              vac_days=(10, 22, 44), share=(.75, .5, .25), cover=(1, 1.25, 1.5), p0=(.6, .5, .3))
BY_LEVEL = {
    "Operational": dict(cph=(600, 1200, 2400), hire_h=(4, 6, 10), train=(200, 500, 1000),
                        trainer_h=(4, 8, 16), colleague_h=(10, 20, 40), weeks=(4, 8, 12)),
    "Professional": dict(cph=(600, 1200, 2400), hire_h=(6, 10, 16), train=(500, 1000, 2000),
                         trainer_h=(8, 16, 24), colleague_h=(20, 40, 80), weeks=(12, 20, 28)),
    "Managerial": dict(cph=(2400, 5000, 10625), hire_h=(10, 16, 24), train=(1000, 2000, 4000),
                       trainer_h=(8, 16, 24), colleague_h=(20, 40, 80), weeks=(18, 26, 36)),
}
US_SALARY = {"Operational": 47445, "Professional": 82659, "Managerial": 126526}
ONCOST = 0.429
ATTRITION = (.06, .12, .23)
ORGS = {50: (.70, .25, .05), 500: (.60, .30, .10), 5000: (.55, .35, .10)}


def inputs(level, case="base"):
    i = CASES.index(case)
    return {k: v[i] for k, v in {**COMMON, **BY_LEVEL[level]}.items()}


def components(loaded_pay, hr_rate, mgr_rate, p):
    """loaded_pay: annual employment cost. p: parameter dict. Works on numbers or numpy arrays."""
    daily, weekly, hourly = loaded_pay / 260, loaded_pay / 52, loaded_pay / 2080
    return {
        "C1 Exit": p["hr_h"] * hr_rate + p["mgr_h"] * mgr_rate + p["exit_direct"],
        "C2 Vacancy": p["vac_days"] * daily * (p["M"] * (1 - p["share"]) + p["share"] * p["cover"] - 1),
        "C3 Recruitment": p["cph"] + p["hire_h"] * mgr_rate,
        "C4 Onboarding": p["train"] + p["trainer_h"] * hr_rate + p["colleague_h"] * hourly,
        "C5 Ramp-up": p["M"] * weekly * p["weeks"] * (1 - p["p0"]) / 2,
    }


def us_components(level, case="base"):
    loaded = lambda lv: US_SALARY[lv] * (1 + ONCOST)
    return components(loaded(level), loaded("Professional") / 2080, loaded("Managerial") / 2080,
                      inputs(level, case))


def us_org_cost(size, case="base"):
    rate = ATTRITION[CASES.index(case)]
    return sum(size * share * rate * sum(us_components(lv, case).values())
               for lv, share in zip(LEVELS, ORGS[size]))


# ---------- Indian start-up version ----------
def inr_params(level, case="base"):
    """Rupee defaults. All are ASSUMPTIONS to be replaced with the company's own figures."""
    i = CASES.index(case)
    p = inputs(level, case)
    p.update(exit_direct=(0, 0, 5000)[i],
             cph={"Operational": (15000, 30000, 60000), "Professional": (30000, 60000, 120000),
                  "Managerial": (100000, 200000, 400000)}[level][i],
             train={"Operational": (6000, 12000, 25000), "Professional": (12000, 25000, 50000),
                    "Managerial": (25000, 50000, 100000)}[level][i],
             time_to_fill=(30, 45, 66)[i], notice=(40, 30, 22)[i], joining_costs=0)
    return p


def inr_components(ctc, level, case="base", hr_rate=600, mgr_rate=1200, **overrides):
    p = {**inr_params(level, case), **overrides}
    p["vac_days"] = np.maximum(0, p["time_to_fill"] - p["notice"])
    c = components(ctc, hr_rate, mgr_rate, p)  # CTC already includes employer contributions
    c["C3 Recruitment"] += p["joining_costs"]
    return c


def monte_carlo(ctc, level, n=10000, seed=1, **fixed):
    """Triangular draw for every uncertain input; returns n cost-per-leaver values."""
    rng = np.random.default_rng(seed)
    cols = [inr_params(level, c) for c in CASES]
    draw = {}
    for k in cols[1]:
        a, m, b = (col[k] for col in cols)
        lo, hi = min(a, b), max(a, b)
        draw[k] = np.full(n, m) if lo == hi else rng.triangular(min(lo, m), m, max(hi, m), n)
    draw.update(fixed)
    draw["vac_days"] = np.maximum(0, draw["time_to_fill"] - draw["notice"])
    total = sum(components(ctc, 600, 1200, draw).values()) + draw["joining_costs"]
    return total


def break_even_points(spend_per_employee, cost_per_leaver):
    return spend_per_employee / cost_per_leaver * 100
