"""Run from the project folder:  python tests/check_app.py"""
import hashlib, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from streamlit.testing.v1 import AppTest
from soilwatch import charts, data

PAGES = ["overview", "geography", "soil", "practices", "polymers", "reliability", "explorer", "story"]
failures = []


def check(name, test):
    try:
        test()
        print("PASS", name)
    except Exception as error:
        failures.append(name)
        print("FAIL", name, "->", repr(error)[:300])


def open_page(page):
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    app.switch_page(f"views/{page}.py").run()
    ok(app)
    return app


def ok(app):
    assert not app.exception, app.exception[0].message


def find(items, label):
    return next(w for w in items if w.label.startswith(label))


def files():
    assert len(list((ROOT / "raw data").glob("*.csv"))) == 8
    assert len(list((ROOT / "cleaned_data").glob("*.csv"))) == 6


def numbers():
    df, p = data.survey(), data.polymers()
    rho = data.correlations(df).set_index("Property")["rho"]
    pr = data.practice_table(data.sites()).set_index("Practice")
    assert (len(df), df["Site"].nunique(), len(p), p["ID"].nunique()) == (576, 192, 6851, 20)
    assert round(df["MP_number"].median(), 2) == 90.92
    assert round(rho["NH4"], 3) == 0.595 and round(rho["PO4"], 3) == -0.412
    assert round(pr.loc["Irrigation_pipes", "Yes median"], 1) == 875.1
    assert pr.loc["Irrigation_pipes", "Yes n"] == 86
    assert data.shares(p)["Records"].iloc[0] == 2212 and round(p["Quality"].mean(), 1) == 82.2
    assert len(data.iqr_outliers(df)) == 48


def all_options(page):
    app = open_page(page)
    for kind in ("selectbox", "radio"):
        for i in range(len(getattr(app, kind))):
            for option in list(getattr(app, kind)[i].options):
                widget = getattr(app, kind)[i]
                value = {"0–10 cm": 10, "10–20 cm": 20, "20–30 cm": 30}.get(option, option)
                if widget.label.startswith("Depth") and option != "All":
                    value = int(option)
                if widget.label == "Practice":
                    value = option.replace(" ", "_")
                widget.set_value(value).run()
                ok(app)


def geography_filters():
    app = open_page("geography")
    find(app.multiselect, "Depth").set_value([10]).run(); ok(app)
    assert app.dataframe[0].value["count"].sum() == 190
    find(app.toggle, "Log").set_value(False).run(); ok(app)
    find(app.multiselect, "Countries").set_value([]).run(); ok(app)
    assert app.info, "empty selection should show a message"


def soil_country():
    app = open_page("soil")
    find(app.selectbox, "Country").set_value("Egypt").run(); ok(app)
    assert app.metric[1].value == "120"


def polymer_percentages():
    app = open_page("polymers")
    find(app.selectbox, "Country").set_value("India").run()
    find(app.radio, "Show").set_value("All").run(); ok(app)
    table = app.dataframe[0].value
    assert table["Records"].sum() == 387 and abs(table["Percent"].sum() - 100) < 0.1
    find(app.toggle, "Remove").set_value(True).run(); ok(app)
    assert app.dataframe[0].value["Records"].sum() == 362


def donut_matches_table():
    shares = data.shares(data.polymers())
    values = charts.donut(shares, 10).data[0].values
    assert abs(100 * values[0] / sum(values) - shares["Percent"].iloc[0]) < 0.01


def reliability_controls():
    app = open_page("reliability")
    for limit in (10, 90):
        app.slider[0].set_value(limit).run(); ok(app)
    app.multiselect[0].set_value([]).run(); ok(app)


def explorer_stats():
    app = open_page("explorer")
    before = app.metric[1].value
    app.radio[0].set_value(30).run(); ok(app)
    assert before == "84.4" and app.metric[1].value == "102.1"


def story_buttons():
    app = open_page("story")
    for _ in range(6):
        find(app.button, "Next").click().run(); ok(app)
    assert app.session_state["chapter"].startswith("Conclusions")
    find(app.button, "Previous").click().run(); ok(app)
    assert app.session_state["chapter"].startswith("Reliability")
    app.switch_page("views/soil.py").run()
    app.switch_page("views/story.py").run(); ok(app)
    assert app.session_state["chapter"].startswith("Reliability"), "chapter was forgotten"


check("data files present", files)
check("important numbers", numbers)
for page in PAGES:
    check(f"{page}: opens, all dropdowns and radios", lambda: all_options(page))
for test in (geography_filters, soil_country, polymer_percentages, donut_matches_table, reliability_controls,
             explorer_stats, story_buttons):
    check(test.__name__, test)
print("\nFAILED:" if failures else "\nALL TESTS PASSED", ", ".join(failures))
sys.exit(1 if failures else 0)
