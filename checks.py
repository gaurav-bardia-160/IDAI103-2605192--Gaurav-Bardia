"""Reads a plan before the athlete sees it and lists anything that breaks a rule.

Gemini usually follows the prompt, but not always. These are simple word checks,
so they catch common mistakes, not every mistake.
"""

import re

WEEKLY = {"Full-body workout", "Injury-safe training", "Weekly nutrition", "No-equipment training"}
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

DAIRY = r"milk|yogh?urt|curd|dahi|paneer|cheese|butter|ghee|lassi|raita|buttermilk|whey|kheer|khoya|mawa|chaas"
MEAT = r"chicken|beef|mutton|lamb|turkey|pork|ham|bacon|meat"
FISH = r"fish|tuna|salmon|sardines?|prawns?|shrimps?"
EGG = r"eggs?|omelettes?"
ROOTS = r"potato(?:es)?|carrots?|onions?|garlic|ginger|radish(?:es)?|beetroots?|turnips?|aloo|pyaaz|pyaz|gajar|adrak|lehsun|mooli"

ALLERGENS = {
    "Peanuts": r"peanuts?|groundnuts?",
    "Tree nuts": r"nuts|almonds?|walnuts?|cashews?|pistachios?|hazelnuts?|pecans?",
    "Milk": DAIRY,
    "Egg": EGG,
    "Wheat": r"wheat|rotis?|chapatis?|parathas?|bread|toast|pasta|noodles|semolina|suji|rava|maida|naan|dalia|upma|sandwich(?:es)?",
    "Soy": r"soya?|tofu|tempeh|edamame",
    "Fish": FISH,
}
DIET_AVOIDS = {
    "Vegetarian": f"{MEAT}|{FISH}|{EGG}",
    "Vegan": f"{MEAT}|{FISH}|{EGG}|{DAIRY}|honey",
    "Eggetarian": f"{MEAT}|{FISH}",
    "Jain": f"{MEAT}|{FISH}|{EGG}|{ROOTS}|honey",
}
# Foods that contain a listed word but are fine, such as soy milk for a milk allergy.
NOT_DAIRY = (r"\b(?:soya?|almond|oat|rice|coconut|cashew|plant(?:-based)?|vegan|dairy-free|non-dairy)"
             rf"[ -](?:{DAIRY})\b|\b(?:peanut|nut|almond|cashew|seed) butter\b|\bbutter beans?\b")
NOT_WHEAT = (r"\b(?:gluten-free|wheat-free|rice|millet|bajra|jowar|ragi|corn|besan) "
             r"(?:rotis?|chapatis?|parathas?|bread|toast|pasta|noodles)\b")

HIGH_IMPACT = (r"sprint\w*|jump\w*|hops?|hopping|burpees?|high knees|mountain climbers?|"
               r"skaters?|bounding|shuttle runs?|jogging|jog")
LEG_AREAS = ("Knee", "Ankle or foot", "Hip", "Thigh", "Shin or calf", "Back")
ROOF = r"\b(?:roof\w*|balcon\w*|terrace)\b"


def words_in(pattern, text):
    return sorted(set(re.findall(rf"\b(?:{pattern})\b", text)))


def on_a_roof(extra):
    return bool(re.search(ROOF, extra.lower()))


def food_problems(profile, text):
    problems = []
    for allergy in profile["Food allergies"].split(", "):
        if allergy in ALLERGENS:
            pattern = ALLERGENS[allergy]
        elif allergy != "None":
            pattern = re.escape(allergy.lower())  # typed in by the athlete
        else:
            continue
        safe = {"Milk": NOT_DAIRY, "Wheat": NOT_WHEAT}.get(allergy)
        found = words_in(pattern, re.sub(safe, " ", text) if safe else text)
        if found:
            problems.append(f"{', '.join(found)} may not be safe with the allergy: {allergy}")
    avoid = DIET_AVOIDS.get(profile["Diet"])
    if avoid:
        found = words_in(avoid, re.sub(NOT_DAIRY, " ", text))
        if found:
            problems.append(f"{', '.join(found)} may not fit the {profile['Diet']} diet")
    return problems


def movement_problems(profile, extra, rows):
    legs_recovering = (profile["Injury status"].startswith("Recovering")
                       and any(area in profile["Injuries or risk areas"] for area in LEG_AREAS))
    roof = on_a_roof(extra)
    if not (legs_recovering or roof):
        return []
    text = ""
    for row in rows:
        details = row.details.lower()
        if re.search(r"\b(?:watch\w*|visuali[sz]\w*|imagin\w*|picture)\b", details):
            continue  # thinking about sprinting is fine
        # "No jumping" and "avoid sprinting" are fine too, so drop those phrases.
        text += " " + re.sub(r"\b(?:no|not|never|avoid\w*|without)\b[^.;]*", " ", details)
    found = words_in(HIGH_IMPACT, text)
    if not found:
        return []
    reason = "on a rooftop or balcony" if roof else f"while recovering ({profile['Injuries or risk areas']})"
    return [f"{', '.join(found)} may not be safe {reason}"]


def find_problems(feature, profile, extra, plan):
    """Return a list of problems in plain English. An empty list means none were found."""
    problems = []
    if feature in WEEKLY:
        labels = " ".join(row.when for row in plan.plan)
        if len(plan.plan) != 7 or not all(day in labels for day in DAYS):
            problems.append("The plan should have exactly one row for each day, Monday to Sunday")
        training = [row.details.strip().lower() for row in plan.plan
                    if "rest" not in f"{row.activity} {row.details}".lower()]
        if len(training) != len(set(training)):
            problems.append("Two days are exactly the same")
    if feature in ("Weekly nutrition", "Hydration plan"):
        problems += food_problems(profile, " ".join(row.details for row in plan.plan).lower())
    else:
        problems += movement_problems(profile, extra, plan.plan)
    return problems
