"""Tests that use a fake Gemini, so they need no key and no internet."""
import sys
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from google import genai
from google.genai import errors
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import checks  # noqa: E402
from look import COURTS, DIET_ICONS, TILES  # noqa: E402
from plan_pdf import make_pdf  # noqa: E402
from prompts import DIET_RULES, FEATURES, INJURY_RULES, SPORTS, build_prompt  # noqa: E402


class FakeGemini:
    calls = []
    error = None
    empty = False

    def __init__(self, **kwargs):
        self.models = self

    def generate_content(self, **kwargs):
        FakeGemini.calls.append(kwargs)
        if FakeGemini.error:
            raise FakeGemini.error
        plan_class = kwargs["config"].response_schema
        parsed = None if FakeGemini.empty else plan_class(
            summary="Test summary",
            plan=[dict(when="Monday", activity="Squats", details="3 x 10", why="Power")],
            tips=["Sleep well"], safety=["Rest"])
        return SimpleNamespace(parsed=parsed)


@pytest.fixture
def app(monkeypatch):
    FakeGemini.calls, FakeGemini.error, FakeGemini.empty = [], None, False
    monkeypatch.setattr(genai, "Client", FakeGemini)
    monkeypatch.setattr(checks, "find_problems", lambda *args: [])  # tested on their own below
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
    at.secrets["GEMINI_API_KEY"] = "fake"
    return at.run()


def widget(items, label):
    return next(w for w in items if w.label == label)


def submit(at):
    widget(at.button, "Get my plan").click()
    return at.run()


def test_there_are_ten_features():
    assert len(FEATURES) == 10


@pytest.mark.parametrize("name", FEATURES)
def test_every_prompt_has_profile_and_task(name):
    prompt = build_prompt(name, {"Sport": "Cricket", "Injury": "knee strain"}, "my extra")
    assert "knee strain" in prompt and FEATURES[name]["task"] in prompt
    assert ("my extra" in prompt) == ("extra" in FEATURES[name])


def test_plan_is_shown_and_settings_are_sent(app):
    submit(app)
    assert not app.exception
    assert [c.label for c in app.checkbox] == ["Monday: Squats"]
    config = FakeGemini.calls[0]["config"]
    assert (config.temperature, config.top_p) == (0.4, 0.9)


def test_painful_injury_reaches_prompt_and_shows_warning(app):
    widget(app.button, "Knee").click().run()
    widget(app.button, "Shoulder").click().run()
    app.radio[0].set_value("Still painful, or not cleared to train").run()
    submit(app)
    assert "- Injuries or risk areas: Knee, Shoulder" in FakeGemini.calls[0]["contents"]
    assert INJURY_RULES["Still painful"] in FakeGemini.calls[0]["contents"]
    assert "doctor" in app.error[0].value


def test_other_sport_needs_a_name(app):
    app.session_state.sport = "Other"
    app.run()
    submit(app)
    assert not FakeGemini.calls
    assert "Enter your sport" in app.error[0].value


@pytest.mark.parametrize("code,text", [(429, "limit"), (403, "API key"), (404, "not found"), (503, "busy")])
def test_api_errors_are_explained_and_logged(app, code, text):
    FakeGemini.error = errors.APIError(code, {"error": {"message": "x"}})
    submit(app)
    assert not app.exception
    assert text in app.error[0].value
    assert app.session_state.log[0]["Result"].startswith("ERROR")


def test_empty_answer_is_handled(app):
    FakeGemini.empty = True
    submit(app)
    assert not app.exception and "could not finish" in app.error[0].value


def test_log_grows_with_each_request(app):
    submit(app)
    submit(app)
    assert not app.exception
    assert len(app.session_state.log) == 2


def test_no_injury_rule_without_an_injury(app):
    submit(app)
    assert "INJURY RULE" not in FakeGemini.calls[0]["contents"]


def test_dropped_connection_is_retried_once(app):
    FakeGemini.error = httpx.ConnectError("dropped")
    submit(app)
    assert len(FakeGemini.calls) == 2
    assert not app.exception and "internet connection" in app.error[0].value


def test_every_position_has_a_place_on_its_court():
    for sport, positions in SPORTS.items():
        assert set(COURTS[sport]["spots"]) == set(positions)


@pytest.mark.parametrize("sport", SPORTS)
def test_page_works_for_every_sport(app, sport):
    app.session_state.sport = sport
    app.run()
    assert not app.exception


def test_clicking_the_court_and_a_tile_changes_the_request(app):
    widget(app.button, "Striker").click().run()
    widget(app.button, "Pre-match mindset").click().run()
    submit(app)
    assert not app.exception
    prompt = FakeGemini.calls[0]["contents"]
    assert "- Position: Striker" in prompt
    assert FEATURES["Pre-match mindset"]["task"] in prompt


def test_ticking_steps_updates_progress_and_resets_for_a_new_plan(app):
    submit(app)
    app.checkbox[0].check().run()
    assert not app.exception and app.checkbox[0].value
    submit(app)
    assert not app.checkbox[0].value


def test_every_feature_has_a_tile():
    assert set(TILES) == set(FEATURES)


def test_tapping_a_body_part_twice_removes_it(app):
    widget(app.button, "Knee").click().run()
    assert app.radio
    widget(app.button, "Knee").click().run()
    assert not app.radio
    submit(app)
    assert "- Injuries or risk areas: None" in FakeGemini.calls[0]["contents"]


def test_typed_injury_and_allergies_reach_the_prompt(app):
    widget(app.button, "Something else").click().run()
    widget(app.text_input, "What else should CoachBot know?").set_value("asthma").run()
    app.radio[0].set_value("Recovering, and cleared to train by a doctor").run()
    widget(app.button_group, "Food allergies (tap all that apply)").set_value(["Milk", "Other"]).run()
    widget(app.text_input, "Which other food?").set_value("sesame").run()
    submit(app)
    prompt = FakeGemini.calls[0]["contents"]
    assert "- Injuries or risk areas: asthma" in prompt
    assert "- Food allergies: Milk, sesame" in prompt


def test_status_survives_second_injury(app):
    widget(app.button,"Knee").click().run()
    app.radio[0].set_value("Still painful, or not cleared to train").run()
    widget(app.button,"Shoulder").click().run()
    assert app.radio[0].value.startswith("Still painful")

def test_injury_status_not_assumed(app):
    widget(app.button,"Knee").click().run()
    assert app.radio[0].value is None

def test_other_allergy_box_stays(app):
    g=lambda: widget(app.button_group,"Food allergies (tap all that apply)")
    g().set_value(["Milk","Other"]).run(); app.run(); app.run()
    assert "Other" in g().value
    assert any(t.label=="Which other food?" for t in app.text_input)

def test_settings_kept_when_switching_feature(app):
    app.slider(key="temp_Full-body workout").set_value(0.9).run()
    widget(app.button,"Hydration plan").click().run()
    widget(app.button,"Full-body workout").click().run()
    assert app.slider(key="temp_Full-body workout").value==0.9

def test_position_kept_when_switching_sport(app):
    widget(app.button,"Striker").click().run()
    app.session_state.sport="Cricket"; app.run()
    app.session_state.sport="Football"; app.run()
    assert app.session_state["position_Football"]=="Striker"

def test_dollar_and_tilde_shown_as_typed(app,monkeypatch):
    def gen(self,**k):
        P=k["config"].response_schema
        return SimpleNamespace(parsed=P(summary="costs $5 or $9",plan=[dict(when="Mon",activity="Run",details="~10 min then ~5 min",why="x")],tips=["t"],safety=["s"]))
    monkeypatch.setattr(FakeGemini,"generate_content",gen); submit(app)
    text=" ".join(m.value for m in app.markdown)
    assert r"\$5" in text and r"\~10" in text

def test_log_records_age(app):
    submit(app); assert app.session_state.log[0]["Age"]==15

def test_plan_needs_an_injury_answer(app):
    widget(app.button, "Knee").click().run()
    submit(app)
    assert not FakeGemini.calls
    assert "how your injury is now" in app.error[0].value


def test_failed_request_keeps_the_last_plan(app):
    submit(app)
    FakeGemini.error = errors.APIError(503, {"error": {"message": "x"}})
    submit(app)
    assert "busy" in app.error[0].value
    assert app.checkbox


def test_every_diet_is_explained_to_gemini():
    assert set(DIET_RULES) == set(DIET_ICONS)
    assert "potato" in build_prompt("Weekly nutrition", {"Diet": "Jain"})


def test_busy_server_is_retried_once(app):
    FakeGemini.error = errors.ServerError(504, {"error": {"message": "x"}})
    submit(app)
    assert len(FakeGemini.calls) == 2
    assert not app.exception and "busy" in app.error[0].value


def test_return_goal_needs_an_injured_area(app):
    widget(app.button_group, "Main goal").set_value("Return after an injury").run()
    submit(app)
    assert not FakeGemini.calls
    assert "body picture" in app.error[0].value
    widget(app.button, "Knee").click().run()
    app.radio[0].set_value("Recovering, and cleared to train by a doctor").run()
    submit(app)
    assert len(FakeGemini.calls) == 1


@pytest.mark.parametrize("text", ["short", "long words " * 120, "caf\u00e9 \u2013 5\u201310 min \u2265 3 \u2019 \u0915\u092c\u0921\u0940 \U0001F3CF", "x" * 400])
def test_pdf_copes_with_any_text(text):
    row = SimpleNamespace(when="Day 1", activity=text, details=text, why=text)
    plan = SimpleNamespace(summary=text, plan=[row] * 7, tips=[text] * 3, safety=[text])
    assert make_pdf(text, plan, None, "#0F2797").startswith(b"%PDF")


def row(when="Monday", activity="Work", details="3 x 10 squats", why="Power"):
    return SimpleNamespace(when=when, activity=activity, details=details, why=why)


def problems(feature, details, extra="", **changes):
    profile = {"Injuries or risk areas": "None", "Injury status": "No injury reported",
               "Diet": "Non-vegetarian", "Food allergies": "None", **changes}
    return checks.find_problems(feature, profile, extra, SimpleNamespace(plan=[row(details=details)]))


@pytest.mark.parametrize("allergy,food,is_bad", [
    ("Milk", "1 cup yogurt", True), ("Milk", "oats with soy milk", False), ("Milk", "toast with peanut butter", False),
    ("Tree nuts", "a handful of almonds", True), ("Peanuts", "peanut chutney", True), ("Egg", "eggplant curry", False),
    ("Egg", "2 boiled eggs", True), ("Wheat", "2 rotis", True), ("Wheat", "2 jowar rotis", False),
    ("Wheat", "buckwheat porridge", False), ("Soy", "tofu curry", True), ("Fish", "grilled tuna", True),
    ("Milk, sesame", "sesame rice", True), ("None", "yogurt, eggs and almonds", False),
])
def test_allergy_check(allergy, food, is_bad):
    assert bool(problems("Hydration plan", food, **{"Food allergies": allergy})) == is_bad


@pytest.mark.parametrize("diet,food,is_bad", [
    ("Jain", "potato curry", True), ("Jain", "dal and rice", False), ("Vegan", "paneer", True),
    ("Vegan", "coconut yogurt", False), ("Vegetarian", "chicken", True), ("Vegetarian", "curd rice", False),
    ("Eggetarian", "omelette", False), ("Eggetarian", "fish curry", True),
])
def test_diet_check(diet, food, is_bad):
    assert bool(problems("Hydration plan", food, Diet=diet)) == is_bad


KNEE = {"Injuries or risk areas": "Knee", "Injury status": "Recovering, and cleared to train by a doctor"}


@pytest.mark.parametrize("details,extra,profile,is_bad", [
    ("3 sets of high knees", "my rooftop", {}, True), ("3 sets of high knees", "a park", {}, False),
    ("Slow squats, no jumping", "terrace", {}, False), ("Sprint 10 meters", "", KNEE, True),
    ("Walk slowly. Avoid sprinting.", "", KNEE, False), ("Watch a video of sprint starts", "", KNEE, False),
    ("Sprint 10 meters", "", {}, False),
])
def test_movement_check(details, extra, profile, is_bad):
    assert bool(problems("Decision-making drills", details, extra, **profile)) == is_bad


def test_weekly_check_wants_seven_different_days():
    week = [row(day, details=f"{i} squats") for i, day in enumerate(checks.DAYS)]
    profile = {"Injuries or risk areas": "None", "Injury status": "No injury reported"}
    check = lambda rows: checks.find_problems("Full-body workout", profile, "", SimpleNamespace(plan=rows))
    assert check(week) == []
    assert check(week[:6])
    week[2].details = week[0].details
    assert check(week) == ["Two days are exactly the same"]


@pytest.mark.parametrize("answers,calls,shown,note", [
    ([[]], 1, False, "Passed"),
    ([["bad"], []], 2, False, "Fixed in second answer"),
    ([["bad"], ["bad"]], 2, True, "Still in second answer"),
])
def test_bad_plan_is_sent_back_once(app, monkeypatch, answers, calls, shown, note):
    queue = list(answers)
    monkeypatch.setattr(checks, "find_problems", lambda *args: queue.pop(0))
    submit(app)
    assert not app.exception
    assert len(FakeGemini.calls) == calls
    assert any("Check this plan" in e.value for e in app.error) == shown
    assert note in app.session_state.log[0]["Check"]
    if calls == 2:
        assert "- bad" in FakeGemini.calls[1]["contents"]


def test_rooftop_adds_a_place_rule():
    assert "PLACE RULE" in build_prompt("No-equipment training", {}, "Our rooftop")
    assert "PLACE RULE" not in build_prompt("No-equipment training", {}, "a park")
