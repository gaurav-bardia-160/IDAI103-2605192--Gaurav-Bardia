"""The look of CoachBot AI: page styles and the playing surface at the top.

The header is the athlete's own pitch, court or track. Each position is a real
button placed on the drawing, so they can click where they play.
"""

import base64

import streamlit as st

# Each drawing is 320 wide and 190 high, and attacks from left to right.
COURTS = {
    "Football": {
        "color": "#094A23",
        "lines": '<path d="M160 10V180M10 45H60V145H10M10 72H28V118H10M310 45H260V145H310M310 72H292V118H310"/>'
                 '<circle cx="160" cy="95" r="28"/><rect x="10" y="10" width="300" height="170"/>',
        "spots": {"Goalkeeper": (24, 95), "Defender": (82, 95), "Midfielder": (160, 95),
                  "Winger": (232, 32), "Striker": (270, 95)},
    },
    "Cricket": {
        "color": "#2C4A07",
        "lines": '<ellipse cx="160" cy="95" rx="150" ry="86"/>'
                 '<ellipse cx="160" cy="95" rx="92" ry="52" stroke-dasharray="6 6"/>'
                 '<rect x="122" y="86" width="76" height="18" fill="#D9B77A"/><path d="M130 86V104M190 86V104"/>',
        "spots": {"Batter": (186, 95), "Fast bowler": (72, 95), "Spin bowler": (116, 95),
                  "Wicketkeeper": (232, 95), "All-rounder": (160, 60)},
    },
    "Basketball": {
        "color": "#722C04",
        "lines": '<rect x="10" y="10" width="300" height="170"/><path d="M310 65H215V125H310M310 22H265A78 73 0 0 0 265 168H310"/>'
                 '<path d="M215 65A30 30 0 0 0 215 125M10 65A30 30 0 0 1 10 125"/><circle cx="290" cy="95" r="7"/>',
        "spots": {"Point guard": (140, 95), "Shooting guard": (190, 38), "Small forward": (205, 152),
                  "Power forward": (248, 62), "Center": (266, 112)},
    },
    "Athletics": {
        "color": "#7A1912",
        "lines": '<rect x="10" y="10" width="300" height="170" rx="85"/><rect x="21" y="21" width="278" height="148" rx="74"/>'
                 '<rect x="32" y="32" width="256" height="126" rx="63"/>'
                 '<rect x="43" y="43" width="234" height="104" rx="52" fill="#094A23"/><path d="M225 147V180"/>',
        "spots": {"Sprinter": (212, 163), "Middle-distance runner": (27, 95),
                  "Long-distance runner": (130, 27), "Jumper": (120, 112), "Thrower": (205, 82)},
    },
    "Badminton": {
        "color": "#034A4A",
        "lines": '<rect x="10" y="20" width="300" height="150"/><path d="M10 34H310M10 156H310M28 20V170M292 20V170'
                 'M118 20V170M202 20V170M10 95H118M202 95H310"/><path d="M160 12V178" stroke-width="4" stroke-dasharray="4 3"/>',
        "spots": {"Singles player": (92, 95), "Doubles player": (100, 62)},
    },
    "Field hockey": {
        "color": "#0A3775",
        "lines": '<rect x="10" y="10" width="300" height="170"/><path d="M160 10V180M85 10V180M235 10V180" />'
                 '<path d="M10 40A55 55 0 0 1 10 150M310 40A55 55 0 0 0 310 150M10 82H18V108H10M310 82H302V108H310"/>',
        "spots": {"Goalkeeper": (24, 95), "Defender": (85, 95), "Midfielder": (160, 95),
                  "Forward": (256, 95)},
    },
    "Other": {
        "color": "#392175",
        "lines": '<rect x="10" y="10" width="300" height="170"/><path d="M160 10V180"/><circle cx="160" cy="95" r="34"/>',
        "spots": {},
    },
}

# Feature colours show what kind of help it is.
GROUP_COLORS = {
    "Train": "#0F2797",
    "Protect": "#00493F",
    "Think": "#4D1290",
    "Fuel": "#7F2300",
}

# Feature: (group, icon from Google Material Symbols)
TILES = {
    "Full-body workout": ("Train", "fitness_center"),
    "Injury-safe training": ("Protect", "healing"),
    "Tactical coaching": ("Think", "strategy"),
    "Weekly nutrition": ("Fuel", "restaurant"),
    "Warm-up and cooldown": ("Protect", "directions_run"),
    "Hydration plan": ("Fuel", "water_drop"),
    "Pre-match mindset": ("Think", "psychology"),
    "Decision-making drills": ("Think", "bolt"),
    "Mobility and flexibility": ("Protect", "self_improvement"),
    "No-equipment training": ("Train", "home"),
}

# Outline icons for the other choices (Google Material Symbols).
SPORT_ICONS = {
    "Football": "sports_soccer", "Cricket": "sports_cricket", "Basketball": "sports_basketball",
    "Athletics": "sprint", "Badminton": "sports_tennis", "Field hockey": "sports_hockey", "Other": "sports",
}
GOAL_ICONS = {
    "Build stamina": "favorite", "Get stronger": "fitness_center", "Get faster": "bolt",
    "Improve tactics": "strategy", "Return after an injury": "healing",
    "Prepare for a tournament": "trophy",
}
DIET_ICONS = {
    "Vegetarian": "eco", "Non-vegetarian": "kebab_dining", "Vegan": "psychiatry",
    "Eggetarian": "egg", "Jain": "spa",
}

# Body part: (where its button goes, where it is on the body).
# The body drawing is 320 wide and 310 high.
BODY_PARTS = {
    "Shoulder": ((46, 40), (130, 70)),
    "Elbow": ((46, 92), (110, 108)),
    "Hip": ((46, 144), (146, 148)),
    "Knee": ((46, 196), (145, 204)),
    "Ankle or foot": ((46, 248), (145, 258)),
    "Head or neck": ((274, 40), (160, 48)),
    "Back": ((274, 92), (166, 102)),
    "Wrist or hand": ((274, 144), (214, 148)),
    "Thigh": ((274, 196), (174, 178)),
    "Shin or calf": ((274, 248), (175, 232)),
}
SOMETHING_ELSE = "Something else"


def with_icon(icons):
    """Return a function that puts the right icon in front of a choice."""
    return lambda name: f":material/{icons[name]}: {name}"


# SURFACE, COURT and BODY are replaced with the current choices.
STYLES = """
:root {
  --ink: #0D0F12;
  /* Fine vertical lines and a soft band of light make a flat colour look like brushed metal. */
  --brush: repeating-linear-gradient(90deg, rgba(255,255,255,.035) 0 1px, transparent 1px 3px);
  --sheen: linear-gradient(115deg, rgba(255,255,255,.09), transparent 28%, rgba(255,255,255,.06) 52%, transparent 75%);
  --gunmetal: var(--brush), var(--sheen), linear-gradient(180deg, #31363D, #1F2328);
  --silver: linear-gradient(180deg, #FAFBFC 0%, #D3D8DD 48%, #BCC3CA 52%, #E4E7EA 100%);
  --navy: linear-gradient(180deg, #2F5296 0%, #1B3A78 48%, #14306A 52%, #234680 100%);
  --gold: linear-gradient(180deg, #FBE7A8 0%, #E3BD5B 48%, #CFA23C 52%, #F0D27C 100%);
  --edge: inset 0 1px 0 rgba(255,255,255,.35), inset 0 -1px 0 rgba(0,0,0,.5), 0 6px 18px rgba(0,0,0,.45);
}
.stApp { background: linear-gradient(180deg, #1D2126, #0F1114) fixed; }
[data-testid="stHeader"] { background: transparent; }
.stMainBlockContainer { padding-top: 2rem; max-width: 68rem; }

/* Metal panels */
.st-key-hero, .st-key-about, .st-key-body, .st-key-food, .st-key-plan_title, [class*="st-key-step_"] {
  border: 1px solid #69727D; border-radius: 18px; box-shadow: var(--edge);
}
.st-key-about, .st-key-body, .st-key-food { background: var(--gunmetal); padding: 1.5rem 1.75rem 1.75rem; }

/* Header: the playing surface */
.st-key-hero { background: var(--brush), var(--sheen), SURFACE; padding: 2rem; }
.st-key-hero h1 {
  font-size: clamp(2.7rem, 5.4vw, 4rem); line-height: 1.05; padding: 0 0 .35rem; white-space: nowrap;
  background: linear-gradient(180deg, #FFFFFF 20%, #C9D0D7 55%, #FFFFFF 85%);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.st-key-hero p, .st-key-hero label p { color: #fff; }

.st-key-court {
  position: relative; aspect-ratio: 320 / 190; width: 100%;
  background: url("COURT") center / contain no-repeat;
}
.st-key-court > [class*="st-key-spot_"] { position: absolute; width: auto; transform: translate(-50%, -50%); }
.st-key-court button {
  position: relative; width: 32px; height: 32px; min-height: 0; padding: 0; border-radius: 50%;
  background: var(--silver); border: 2px solid var(--ink); box-shadow: 0 2px 6px rgba(0,0,0,.5); transition: transform .15s;
}
.st-key-court button:hover, .st-key-court button:focus-visible { background: var(--navy); transform: scale(1.2); z-index: 5; }
.st-key-court button p {
  position: absolute; top: calc(100% + 5px); left: 50%; transform: translateX(-50%); white-space: nowrap;
  background: var(--ink); color: #fff; font-size: .8rem !important; font-weight: 600; line-height: 1.2;
  padding: 3px 8px; border-radius: 8px; opacity: 0; pointer-events: none;
}
.st-key-court button:hover p, .st-key-court button:focus-visible p { opacity: 1; }

/* Silver buttons that turn navy when chosen */
.st-key-hero [role="radiogroup"] { flex-wrap: wrap; overflow: visible; mask-image: none; }
button[data-variant="pills"], button[data-variant="segmented_control"], .st-key-bodymap button, .stDownloadButton button {
  background: var(--silver) !important; border: 1px solid var(--ink) !important;
  box-shadow: 0 1px 3px rgba(0,0,0,.5); transition: filter .15s, transform .15s;
}
button[data-variant="pills"], .st-key-bodymap button { border-radius: 12px !important; }
button[data-variant="pills"] *, button[data-variant="segmented_control"] *, .st-key-bodymap button *,
.stDownloadButton button * { color: var(--ink) !important; font-weight: 600; }
button[data-variant="pills"]:hover, button[data-variant="segmented_control"]:hover,
.st-key-bodymap button:hover, .stDownloadButton button:hover { filter: brightness(1.12); transform: translateY(-1px); }
button[data-variant="pills"][data-selected="true"], button[data-variant="segmented_control"][data-selected="true"] {
  background: var(--navy) !important; box-shadow: 0 0 0 2px #9CD0FF, 0 2px 8px rgba(0,0,0,.5);
}
button[data-variant="pills"][data-selected="true"] *, button[data-variant="segmented_control"][data-selected="true"] * {
  color: #fff !important;
}
button[data-variant="segmented_control"][data-selected="true"] { z-index: 1; }
button[data-variant="pills"] [data-testid="stIconMaterial"], button[data-variant="pills"] [role="img"] { font-size: 1.35rem; }
button:focus-visible { outline: 3px solid #CFE8FF !important; outline-offset: 2px; }

/* Profile cards */
.st-key-profile label p { font-weight: 600; }
.st-key-profile [data-testid="stColumn"]:has(.st-key-body) > div,
.st-key-profile [data-testid="stColumn"]:has(.st-key-body) div:has(> .st-key-body), .st-key-body { height: 100%; }
.st-key-age { padding-top: .5rem; }
.st-key-age [data-testid="stSliderThumbValue"] { font-size: 1.75rem; font-weight: 700; color: #9CD0FF; }
[data-testid="stTextInputRootElement"] { background: #0D0F12; border: 1px solid #A5ADB6; }
[data-testid="stTextInputRootElement"] input::placeholder { color: #B4BBC3; opacity: 1; }

/* Body picture */
.st-key-bodymap {
  position: relative; aspect-ratio: 320 / 310; width: 100%; max-width: 34rem; margin: 0 auto;
  background: url("BODY") center / contain no-repeat;
}
.st-key-bodymap > [class*="st-key-part_"] { position: absolute; width: 27%; transform: translate(-50%, -50%); }
.st-key-bodymap > .st-key-part_10 { width: 48%; }
.st-key-bodymap .stButton, .st-key-bodymap button { width: 100%; }
.st-key-bodymap button { min-height: 2.5rem; padding: .3rem .4rem; }
.st-key-bodymap button p { font-size: .9rem; line-height: 1.15; }

/* Feature tiles */
.st-key-tiles { display: grid; grid-template-columns: repeat(5, 1fr); gap: .75rem; }
.st-key-tiles > div, .st-key-tiles .stButton { width: 100% !important; }
.st-key-tiles button {
  width: 100%; min-height: 6.75rem; border: 1px solid rgba(255,255,255,.35); border-radius: 16px; padding: 1rem;
  box-shadow: var(--edge); justify-content: flex-start; align-items: flex-start; text-align: left;
  transition: transform .15s, filter .15s;
}
.st-key-tiles button, .st-key-tiles button * { color: #fff !important; }
.st-key-tiles button > div, .st-key-tiles button > div > span { flex-direction: column; align-items: flex-start; gap: .6rem; width: 100%; }
.st-key-tiles button [data-testid="stIconMaterial"] { font-size: 2rem; width: 2rem; height: 2rem; margin: 0; }
.st-key-tiles button span:has(> [data-testid="stIconMaterial"]) { margin: 0; }
.st-key-tiles button p { font-size: 1.05rem; font-weight: 600; line-height: 1.2; text-align: left; white-space: normal; }
.st-key-tiles button:hover { transform: translateY(-3px); filter: brightness(1.15); }

.st-key-go button { background: var(--navy); border: 2px solid #9CD0FF; padding: .9rem 2.5rem; box-shadow: var(--edge); transition: transform .15s, filter .15s; }
.st-key-go button:hover:enabled { transform: translateY(-2px); filter: brightness(1.08); }
.st-key-go button p { font-size: 1.2rem; font-weight: 700; color: #fff; }
[data-testid="stExpander"] details { background: #1B1F24; border: 1px solid #69727D; }

/* The finished plan */
.st-key-plan_title { background: var(--brush), var(--sheen), var(--planned); padding: 1.75rem 2rem; }
.st-key-plan_title h2, .st-key-plan_title p { color: #fff; }
[data-testid="stProgress"] [role="progressbar"] > div { background: #454C55; }
.st-key-steps { display: grid; grid-template-columns: repeat(2, 1fr); gap: .9rem; align-items: stretch; }
.st-key-steps > div { width: 100% !important; }
[class*="st-key-step_"] {
  background: var(--gunmetal); border-top: 5px solid color-mix(in srgb, var(--planned) 55%, #fff);
  padding: 1.1rem 1.25rem 1.25rem; height: 100%; gap: .6rem;
}
[class*="st-key-step_"] label p { font-family: "Saira", sans-serif; font-size: 1.2rem; font-weight: 700; line-height: 1.25; }
[class*="st-key-step_"] label > span, [class*="st-key-step_"] label > div:first-of-type { border-color: #D3D8DD; }
[class*="st-key-step_"]:has(input:checked) { background: var(--brush), var(--sheen), #103D25; border-color: #7FDDA5; }
.st-key-tips [data-testid="stAlertContainer"], .st-key-safety [data-testid="stAlertContainer"] { box-shadow: var(--edge); }
.st-key-tips [data-testid="stAlertContainer"] { background: var(--gunmetal); border: 1px solid #7FDDA5; }
.st-key-tips [data-testid="stAlertContainer"] * { color: #F2F4F6; }
.st-key-safety [data-testid="stAlertContainer"] { background: var(--gold); border: 1px solid var(--ink); }
.st-key-safety [data-testid="stAlertContainer"] * { color: var(--ink); }

@media (max-width: 900px) { .st-key-tiles { grid-template-columns: repeat(3, 1fr); } }
@media (max-width: 640px) {
  .st-key-hero, .st-key-about, .st-key-body, .st-key-food, .st-key-plan_title { padding: 1.25rem; }
  .st-key-bodymap button p { font-size: .8rem; }
  .st-key-tiles { grid-template-columns: repeat(2, 1fr); }
  .st-key-steps { grid-template-columns: 1fr; }
  .st-key-go, .st-key-go .stButton, .st-key-go button { width: 100% !important; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
"""


def feature_color(feature):
    return GROUP_COLORS[TILES[feature][0]]


def svg_url(width, height, shapes):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">{shapes}</svg>'
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def draw_body(injuries):
    """Draw an outlined body, a line to each button, and a red dot on each injury."""
    def limbs(color, extra):
        # Thick dark lines with slightly thinner white ones on top make an outline.
        return (
            f'<g fill="{color}" stroke="{color}" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="160" cy="28" r="17" stroke-width="{extra}"/>'
            f'<path d="M160 45V64" stroke-width="{13 + extra}"/>'
            f'<path d="M130 70L110 108L106 148M190 70L210 108L214 148" fill="none" stroke-width="{15 + extra}"/>'
            f'<path d="M147 146L145 204V258M173 146L175 204V258" fill="none" stroke-width="{20 + extra}"/>'
            f'<path d="M136 72H184L176 146H144Z" stroke-width="{20 + extra}"/></g>'
        )

    lines = dots = ""
    for name, ((bx, by), (x, y)) in BODY_PARTS.items():
        hurt = name in injuries
        line = f'<path d="M{bx} {by}L{x} {y}" '
        lines += (line + 'stroke="#0D0F12" stroke-width="4"/>'
                  + line + f'stroke="{"#9CD0FF" if hurt else "#D3D8DD"}" stroke-width="1.6"/>')
        dots += (f'<circle cx="{x}" cy="{y}" r="{8 if hurt else 4}" fill="{"#D3140A" if hurt else "#fff"}" '
                 'stroke="#0D0F12" stroke-width="2"/>')
    silver = (
        '<linearGradient id="silver" gradientUnits="userSpaceOnUse" x1="95" y1="0" x2="225" y2="60">'
        '<stop offset="0" stop-color="#8E969F"/><stop offset=".35" stop-color="#EEF0F2"/>'
        '<stop offset=".6" stop-color="#AEB5BC"/><stop offset="1" stop-color="#DDE1E5"/></linearGradient>'
    )
    return silver + limbs("#0D0F12", 5) + limbs("url(#silver)", 0) + lines + dots


def apply_styles(sport, position, feature, planned_feature, injuries):
    """Add the page styles, coloured for the current sport and feature."""
    court = COURTS[sport]
    lines = f'<g fill="none" stroke="#fff" stroke-width="2.5">{court["lines"]}</g>'
    css = STYLES.replace("SURFACE", court["color"]).replace("COURT", svg_url(320, 190, lines))
    css = css.replace("BODY", svg_url(320, 310, draw_body(injuries)))
    css += f":root {{ --planned: {feature_color(planned_feature)}; }}"

    # Put each position button at its place on the court.
    for number, (name, (x, y)) in enumerate(court["spots"].items()):
        css += f".st-key-spot_{number} {{ left: {x / 3.2:.1f}%; top: {y / 1.9:.1f}%; }}"
        if name == position:
            css += (f".st-key-spot_{number} button {{ background: var(--navy) !important; border-color: #fff; box-shadow: 0 0 0 4px #9CD0FF; transform: scale(1.2); }}"
                    f".st-key-spot_{number} button p {{ opacity: 1; }}")

    # The same idea for the body buttons, which can be on or off.
    places = {name: button for name, (button, _) in BODY_PARTS.items()} | {SOMETHING_ELSE: (160, 292)}
    for number, (name, (x, y)) in enumerate(places.items()):
        css += f".st-key-part_{number} {{ left: {x / 3.2:.1f}%; top: {y / 3.1:.1f}%; }}"
        if name in injuries:
            css += (f".st-key-part_{number} button {{ background: var(--navy) !important; box-shadow: 0 0 0 2px #9CD0FF; }}"
                    f".st-key-bodymap .st-key-part_{number} button * {{ color: #fff !important; }}")

    for number, name in enumerate(TILES):
        css += f".st-key-tile_{number} button {{ background: var(--brush), var(--sheen), {feature_color(name)} !important; }}"
        if name == feature:
            css += f".st-key-tile_{number} button {{ box-shadow: 0 0 0 3px #15181C, 0 0 0 6px #6DB6FF; }}"
    st.html(f"<style>{css}</style>")
