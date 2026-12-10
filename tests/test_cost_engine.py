import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import cost_engine as ce


def total(level, case="base"):
    return sum(ce.us_components(level, case).values())


def test_cost_per_leaver_matches_report():
    got = [round(total(lv, c)) for lv in ce.LEVELS for c in ce.CASES]
    assert got == [3031, 9965, 28823, 8951, 27609, 75059, 19267, 52989, 140772]


def test_annual_cost_matches_report():
    for size, vals in {50: (15969, 99165, 528765), 500: (192921, 1173650, 6197215),
                       5000: (2017997, 12265801, 64630746)}.items():
        assert [round(ce.us_org_cost(size, c)) for c in ce.CASES] == list(vals)


def test_break_even():
    assert round(ce.break_even_points(200, 19561), 2) == 1.02


def test_notice_period_removes_vacancy():
    assert ce.inr_components(1_200_000, "Professional", notice=90)["C2 Vacancy"] == 0
