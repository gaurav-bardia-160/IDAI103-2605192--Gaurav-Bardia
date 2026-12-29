"""Try every position with every feature, every injury and every option.

It uses the stand-in Gemini from test_app.py, so it needs no key.

    python tests/sweep.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import checks  # noqa: E402
from look import BODY_PARTS, DIET_ICONS, GOAL_ICONS  # noqa: E402
from prompts import FEATURES, INJURY_RULES, SPORTS  # noqa: E402
from test_app import AppTest, FakeGemini, genai, submit, widget  # noqa: E402

genai.Client = FakeGemini
checks.find_problems = lambda *args: []  # the stand-in plan has only one row
STATUSES = [
    "Healed, but I want to be careful",
    "Recovering, and cleared to train by a doctor",
    "Still painful, or not cleared to train",
]


def new_app():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
    app.secrets["GEMINI_API_KEY"] = "fake"
    return app.run()


def sent_prompt(app):
    """Press the button and return the prompt, or None if a plan was not made."""
    FakeGemini.calls = []
    submit(app)
    if app.exception or len(FakeGemini.calls) != 1 or not app.checkbox:
        return None
    return FakeGemini.calls[0]["contents"]


def report(name, results):
    failed = [case for case, passed in results if not passed]
    print(f"{name}: {len(results) - len(failed)}/{len(results)} passed", failed or "")
    return not failed


def positions_and_features():
    for sport, positions in SPORTS.items():
        app = new_app()
        app.session_state.sport = sport
        app.run()
        if sport == "Other":
            widget(app.text_input, "Which sport?").set_value("Kabaddi").run()
            widget(app.text_input, "Position or event").set_value("Raider").run()
        for position in positions or ["Raider"]:
            if positions:
                widget(app.button, position).click().run()
            for feature, details in FEATURES.items():
                widget(app.button, feature).click().run()
                prompt = sent_prompt(app) or ""
                yield (sport, position, feature), f"Position: {position}" in prompt and details["task"] in prompt


def injuries():
    for part in BODY_PARTS:
        for status in STATUSES:
            app = new_app()
            widget(app.button, part).click().run()
            app.radio[0].set_value(status).run()
            prompt = sent_prompt(app) or ""
            rule = next(rule for start, rule in INJURY_RULES.items() if status.startswith(start))
            yield (part, status), part in prompt and rule in prompt


def options():
    app = new_app()
    widget(app.button, "Knee").click().run()  # needed for the goal "Return after an injury"
    app.radio[0].set_value(STATUSES[0]).run()
    choices = {
        "Main goal": GOAL_ICONS, "Diet": DIET_ICONS,
        "Training intensity": ["Light", "Moderate", "Hard"],
        "How much food do you need?": [
            "Enough for my normal training", "Extra for hard training", "Extra to build muscle"],
    }
    for label, values in choices.items():
        for value in values:
            widget(app.button_group, label).set_value(value).run()
            yield (label, value), value in (sent_prompt(app) or "")
    for age in (10, 45):
        app.slider(key="age").set_value(age).run()
        yield ("Age", age), f"Age: {age}" in (sent_prompt(app) or "")


if __name__ == "__main__":
    passed = [
        report("Every position with every feature", list(positions_and_features())),
        report("Every body part with every injury status", list(injuries())),
        report("Every goal, diet, intensity, food choice and age limit", list(options())),
    ]
    sys.exit(not all(passed))
