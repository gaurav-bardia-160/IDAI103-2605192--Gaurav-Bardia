"""CoachBot AI - a virtual coach for athletes aged 10 to 45.

Run it with:  python -m streamlit run app.py
"""

from datetime import datetime
from pathlib import Path

import httpx
import pandas as pd
import streamlit as st
from google import genai
from google.genai import errors, types
from pydantic import BaseModel

from checks import find_problems
from look import (
    BODY_PARTS, COURTS, DIET_ICONS, GOAL_ICONS, SOMETHING_ELSE, SPORT_ICONS, TILES,
    apply_styles, feature_color, with_icon,
)
from plan_pdf import make_pdf
from prompts import (
    FEATURES, PROMPT_VERSION, SPORTS, SYSTEM_PROMPT, build_fix_prompt, build_prompt,
)

# The newest Gemini Flash models ignore temperature and top_p.
# This one is not on Google's list of models that do.
MODEL = "gemini-3.1-flash-lite"

FAVICON = Path(__file__).parent / "assets" / "favicon.png"
RETURN_GOAL = "Return after an injury"


# ---------- The shape of the answer we ask Gemini for ----------

class PlanRow(BaseModel):
    when: str
    activity: str
    details: str
    why: str


class CoachPlan(BaseModel):
    summary: str
    plan: list[PlanRow]
    tips: list[str]
    safety: list[str]


# ---------- Talking to Gemini ----------

def get_api_key():
    """Read the key from Streamlit secrets, so it is never in the code."""
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except FileNotFoundError:
        return ""


def ask_gemini(prompt, temperature, top_p):
    """Send the prompt and return a CoachPlan."""
    client = genai.Client(
        api_key=get_api_key(),
        http_options=types.HttpOptions(timeout=45_000),  # milliseconds
    )
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=temperature,
        top_p=top_p,
        response_mime_type="application/json",
        response_schema=CoachPlan,
    )
    try:
        response = client.models.generate_content(model=MODEL, contents=prompt, config=config)
    except (httpx.TransportError, errors.ServerError):
        # The connection dropped or Google's server was busy, so try one more time.
        response = client.models.generate_content(model=MODEL, contents=prompt, config=config)
    if not isinstance(response.parsed, CoachPlan) or not response.parsed.plan:
        raise ValueError("Gemini returned an empty or incomplete plan")
    return response.parsed


def get_checked_plan(name, profile, extra, temperature, top_p):
    """Get a plan, check it, and ask Gemini to fix it once if a rule was broken.

    Returns the plan, any problems still in it, and a note for the test log.
    """
    prompt = build_prompt(name, profile, extra)
    plan = ask_gemini(prompt, temperature, top_p)
    problems = find_problems(name, profile, extra, plan)
    if not problems:
        return plan, [], "Passed"
    note = "First answer: " + "; ".join(problems)
    try:
        new_plan = ask_gemini(build_fix_prompt(prompt, problems), temperature, top_p)
    except (errors.APIError, httpx.HTTPError, ValueError):
        return plan, problems, note + ". Could not get a second answer"
    new_problems = find_problems(name, profile, extra, new_plan)
    if len(new_problems) > len(problems):
        return plan, problems, note + ". Second answer was worse"
    if new_problems:
        return new_plan, new_problems, note + ". Still in second answer: " + "; ".join(new_problems)
    return new_plan, [], note + ". Fixed in second answer"


def explain_error(error):
    """Turn a technical error into something the athlete can act on."""
    if isinstance(error, errors.APIError):
        if error.code == 429:
            return "CoachBot has reached its free request limit. Wait a minute and try again."
        if error.code in (400, 401, 403):
            return "Gemini rejected the request. Check that the API key is correct and active."
        if error.code == 404:
            return f"The model {MODEL} was not found. Update MODEL in app.py."
        return "Gemini is busy or unavailable right now. Try again in a minute."
    if isinstance(error, httpx.HTTPError):
        return "CoachBot could not reach Gemini. Check the internet connection and try again."
    return "CoachBot could not finish that plan. Try again, or shorten your answers."


# ---------- Page sections ----------

def choose(key, value):
    """Remember a choice made by clicking a tile or a spot on the court."""
    st.session_state[key] = value


def keep_choices():
    """Streamlit forgets a control's value while it is off the page.

    Saving the value again on every run keeps each feature's settings, and each
    sport's position, for when the athlete comes back to them.
    """
    for key in list(st.session_state):
        if key.startswith(("temp_", "top_p_", "extra_", "position_", "other_")):
            st.session_state[key] = st.session_state[key]


def plain(text):
    """Stop $ and ~ from being read as maths or strikethrough (e.g. "$5 or $9")."""
    return text.replace("$", r"\$").replace("~", r"\~")


def toggle_injury(part):
    """Add a body part to the injury list, or take it off again."""
    injuries = st.session_state.injuries
    if part in injuries:
        injuries.remove(part)
    else:
        injuries.append(part)


def sport_header():
    """Show the header, where the athlete picks a sport and position."""
    with st.container(key="hero"):
        left, right = st.columns([5, 6], gap="large", vertical_alignment="center")
        with left:
            st.title("CoachBot AI", anchor=False)
            st.write("Pick your sport, then tap where you play.")
            sport = st.pills("Sport", list(SPORTS), key="sport", required=True,
                             format_func=with_icon(SPORT_ICONS))
            if sport == "Other":
                sport_name = st.text_input("Which sport?", max_chars=50, key="other_sport")
                position = st.text_input("Position or event", max_chars=50, key="other_position")
            else:
                sport_name = sport
                position = st.pills("Position", SPORTS[sport], key=f"position_{sport}", required=True)
        with right, st.container(key="court"):
            for number, spot in enumerate(COURTS[sport]["spots"]):
                st.button(spot, key=f"spot_{number}", on_click=choose, args=(f"position_{sport}", spot))
    return sport_name.strip(), position.strip()


def about_card():
    with st.container(key="about"):
        st.subheader("About you", anchor=False)
        age = st.slider("Age", 10, 45, 15, key="age")
        goal = st.pills("Main goal", list(GOAL_ICONS), default="Build stamina",
                        required=True, format_func=with_icon(GOAL_ICONS))
        intensity = st.segmented_control("Training intensity", ["Light", "Moderate", "Hard"],
                                         default="Moderate", required=True)
    return age, goal, intensity


def body_card():
    """Tap where it hurts. Returns the injuries as text, and how they are now."""
    with st.container(key="body"):
        st.subheader("Your body", anchor=False)
        st.write("Tap anywhere that is injured or needs care. No injuries? Skip this.")
        with st.container(key="bodymap"):
            for number, part in enumerate([*BODY_PARTS, SOMETHING_ELSE]):
                st.button(part, key=f"part_{number}", on_click=toggle_injury, args=(part,))

        injuries = list(st.session_state.injuries)
        if SOMETHING_ELSE in injuries:
            injuries.remove(SOMETHING_ELSE)
            other = st.text_input("What else should CoachBot know?", max_chars=200,
                                  placeholder="e.g. asthma, broken toe").strip()
            if other:
                injuries.append(other)
        if not injuries:
            return "None", "No injury reported"
        # Nothing is chosen at first, so CoachBot never assumes an injury has healed.
        # The key keeps the answer when another body part is added.
        status = st.radio("How is it now? If you have more than one, answer for the worst.", [
            "Healed, but I want to be careful",
            "Recovering, and cleared to train by a doctor",
            "Still painful, or not cleared to train",
        ], index=None, key="injury_status")
    return ", ".join(injuries), status


def food_card():
    with st.container(key="food"):
        st.subheader("Your food", anchor=False)
        diet = st.pills("Diet", list(DIET_ICONS), default="Vegetarian",
                        required=True, format_func=with_icon(DIET_ICONS))
        allergies = st.pills("Food allergies (tap all that apply)", [
            "Peanuts", "Tree nuts", "Milk", "Egg", "Wheat", "Soy", "Fish", "Other",
        ], selection_mode="multi")
        if "Other" in allergies:
            allergies.remove("Other")
            other = st.text_input("Which other food?", max_chars=150, placeholder="e.g. sesame").strip()
            if other:
                allergies.append(other)
        calories = st.pills("How much food do you need?", [
            "Enough for my normal training", "Extra for hard training", "Extra to build muscle",
        ], default="Enough for my normal training", required=True)
    return diet, ", ".join(allergies) or "None", calories


def profile_form(sport, position):
    """Collect the athlete's details and return them as a dictionary."""
    left, right = st.columns(2, gap="small")
    with left:
        age, goal, intensity = about_card()
        diet, allergies, calories = food_card()
    with right:
        injuries, status = body_card()

    return {
        "Sport": sport,
        "Position": position,
        "Age": age,
        "Main goal": goal,
        "Training intensity": intensity,
        "Injuries or risk areas": injuries,
        "Injury status": status,
        "Diet": diet,
        "Food allergies": allergies,
        "Calorie goal": calories,
    }


def feature_picker():
    """Choose one of the ten features and its settings."""
    st.subheader("What do you need help with?", anchor=False)
    name = st.session_state.feature
    with st.container(key="tiles"):
        for number, tile in enumerate(FEATURES):
            icon = "check_circle" if tile == name else TILES[tile][1]
            st.button(tile, key=f"tile_{number}", icon=f":material/{icon}:",
                      on_click=choose, args=("feature", tile))
    feature = FEATURES[name]
    st.markdown(f"**{name}:** {feature['about']}")
    st.session_state.setdefault(f"temp_{name}", feature["temperature"])
    st.session_state.setdefault(f"top_p_{name}", 0.9)

    extra = ""
    if "extra" in feature:
        extra = st.text_input(feature["extra"], max_chars=200,
                              placeholder=feature["placeholder"], key=f"extra_{name}").strip()

    with st.expander("Coaching style (advanced)"):
        # The key includes the feature name, so each feature keeps its own setting.
        temperature = st.slider(
            "Safe ↔ Creative (temperature)", 0.0, 1.0, step=0.1, key=f"temp_{name}",
            help="Low gives careful, predictable plans. High gives more varied ideas.",
        )
        top_p = st.slider(
            "Variety (top-p)", 0.1, 1.0, step=0.05, key=f"top_p_{name}",
            help="Lower values make CoachBot stick to its most likely words.",
        )
    return name, extra, temperature, top_p


def plan_as_text(result):
    """Turn a plan into plain text for the test log."""
    plan = result["plan"]
    lines = [f"# {result['title']}", "", plan.summary, ""]
    for row in plan.plan:
        lines += [f"## {row.when}: {row.activity}", row.details, f"Why: {row.why}", ""]
    lines += ["## Tips"] + [f"- {tip}" for tip in plan.tips]
    lines += ["", "## Stay safe"] + [f"- {item}" for item in plan.safety]
    return "\n".join(lines)


def show_plan(result):
    plan = result["plan"]
    with st.container(key="plan_title"):
        st.header(plain(result["title"]), anchor=False)
        st.write(plain(plan.summary))

    if result["painful"]:
        st.error("You said your injury is painful or not cleared. See a doctor or "
                 "physiotherapist before you train.")

    if result.get("problems"):
        st.error("**Check this plan carefully before you use it.** CoachBot found something that "
                 "may not suit you:\n\n" + "\n".join(f"- {plain(p)}" for p in result["problems"]))

    # The keys include the plan's number, so a new plan starts with nothing ticked.
    keys = [f"done_{result['number']}_{i}" for i in range(len(plan.plan))]
    done = sum(st.session_state.get(key, False) for key in keys)
    st.progress(done / len(keys), text=f"{done} of {len(keys)} done. Tick each one as you finish it.")
    if done == len(keys) and not result.get("celebrated"):
        result["celebrated"] = True
        st.balloons()

    with st.container(key="steps"):
        for i, (key, row) in enumerate(zip(keys, plan.plan)):
            with st.container(key=f"step_{i}"):
                st.checkbox(plain(f"{row.when}: {row.activity}"), key=key)
                st.write(plain(row.details))
                st.markdown(f"**Why:** {plain(row.why)}")

    with st.container(key="tips"):
        st.success("**Tips**\n\n" + "\n".join(f"- {plain(tip)}" for tip in plan.tips))
    with st.container(key="safety"):
        st.warning(
            "**Stay safe**\n\n" + "\n".join(f"- {plain(item)}" for item in plan.safety)
            + "\n- Stop if you feel pain, dizzy or unwell, and tell someone near you."
            + "\n- CoachBot is an AI and can be wrong. Check with a coach or doctor."
        )
    pdf = make_pdf(result["title"], plan, result.get("profile"), feature_color(result["feature"]),
                   result.get("problems", ()))
    st.download_button("Download plan (PDF)", pdf, "coachbot_plan.pdf", "application/pdf",
                       icon=":material/download:")


def show_test_log():
    """Every request is logged, so prompts and settings can be compared."""
    log = st.session_state.log
    with st.expander(f"Test log ({len(log)})"):
        st.write("Rate and comment on each answer, then download the log before you close "
                 "the page. It is not saved anywhere else.")
        table = pd.DataFrame(log)
        edited = st.data_editor(
            table, hide_index=True, key=f"log_{len(log)}",
            column_order=["Rating", "Notes", *[c for c in table if c not in ("Rating", "Notes")]],
            disabled=[c for c in table if c not in ("Rating", "Notes")],
            column_config={
                "Rating": st.column_config.NumberColumn("Rating (1-5)", min_value=1, max_value=5, step=1),
                "Notes": st.column_config.TextColumn("Notes"),
            },
        )
        # Keep the ratings when the next answer adds a row.
        st.session_state.log_edited = edited.to_dict("records")
        st.download_button("Download log", edited.to_csv(index=False).encode("utf-8-sig"),
                           "test_log.csv", "text/csv")


def add_to_log(name, profile, extra, temperature, top_p, outcome, check_note):
    log = st.session_state.get("log_edited", st.session_state.log)
    log.append({
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Feature": name,
        **profile,
        "Extra": extra,
        "Temperature": temperature,
        "Top-p": top_p,
        "Prompt version": PROMPT_VERSION,
        "Model": MODEL,
        "Check": check_note,
        "Result": outcome,
        "Rating": None,
        "Notes": "",
    })
    st.session_state.log = log


# ---------- The page ----------

def main():
    st.set_page_config(page_title="CoachBot AI", page_icon=str(FAVICON))
    st.session_state.setdefault("log", [])
    keep_choices()
    st.session_state.setdefault("sport", "Football")
    st.session_state.setdefault("feature", "Full-body workout")
    st.session_state.setdefault("injuries", [])

    # Styles go on the page first, so read the current choices from memory.
    sport = st.session_state.sport
    if SPORTS[sport]:
        st.session_state.setdefault(f"position_{sport}", SPORTS[sport][0])
    feature = st.session_state.feature
    planned = st.session_state.get("result", {}).get("feature", feature)
    apply_styles(sport, st.session_state.get(f"position_{sport}"), feature, planned, st.session_state.injuries)

    has_key = bool(get_api_key())
    if not has_key:
        st.info("CoachBot needs a Gemini API key. Add GEMINI_API_KEY to "
                ".streamlit/secrets.toml, then refresh the page.")

    sport, position = sport_header()
    with st.container(key="profile"):
        profile = profile_form(sport, position)
    name, extra, temperature, top_p = feature_picker()

    if st.button("Get my plan", type="primary", disabled=not has_key, key="go"):
        if not profile["Sport"] or not profile["Position"]:
            st.error("Enter your sport and position first.")
        elif profile["Main goal"] == RETURN_GOAL and profile["Injuries or risk areas"] == "None":
            # Without this, CoachBot would plan as if nothing was ever injured.
            st.error(f"Your goal is \"{RETURN_GOAL}\". Tap the injured area on the body "
                     "picture, or choose another goal.")
        elif not profile["Injury status"]:
            st.error("Tell CoachBot how your injury is now. The question is under the body picture.")
        else:
            try:
                with st.spinner("CoachBot is writing and checking your plan..."):
                    plan, problems, note = get_checked_plan(name, profile, extra, temperature, top_p)
            except (errors.APIError, httpx.HTTPError, ValueError) as error:
                st.error(explain_error(error))
                add_to_log(name, profile, extra, temperature, top_p, f"ERROR: {error}", "")
            else:
                result = {
                    "title": f"{name}: {profile['Sport']}, {profile['Position'].lower()}",
                    "plan": plan,
                    "feature": name,
                    "profile": profile,
                    "problems": problems,
                    "number": len(st.session_state.log),
                    "painful": profile["Injury status"].startswith("Still painful"),
                }
                st.session_state.result = result
                add_to_log(name, profile, extra, temperature, top_p, plan_as_text(result), note)
                st.rerun()  # redraw so the plan gets this feature's colour

    if "result" in st.session_state:
        show_plan(st.session_state.result)
    if st.session_state.log:
        show_test_log()


if __name__ == "__main__":
    main()
