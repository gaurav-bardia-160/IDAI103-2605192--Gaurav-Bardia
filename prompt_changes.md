# Prompt changes

Checks run with real Gemini answers (`gemini-3.1-flash-lite`, top-p 0.9, each feature's
default temperature). Test athlete: 15-year-old cricket fast bowler, vegetarian,
allergic to peanuts and milk, with a knee strain and a sore shoulder.

| Problem seen in v1 | Change in v2 | Result in v2 |
|---|---|---|
| Decision drills told a recovering athlete to sprint and pivot | Added an injury rule that changes with the injury status | Standing and slow-walking drills only |
| A "still painful" athlete was given walks and mobility work | New rule: no exercise at all until cleared | Doctor visit, rest, match study and visualization |
| Nutrition repeated the same lunch every day and often left out snack timing | Asked for variety and a snack time | Lunches vary, most snacks have a time |
| Pre-match routine ignored the athlete's worry (the last over) | At least two rows must cover it | Two rows on the last over |
| Rooftop plan did not mention the edge | Added a rooftop and balcony rule | Slow exercises on the spot, with an edge warning |
| While testing v2: planks for a sore shoulder | No weight on the arms | No planks in the retest |
| While testing v2: almonds despite a peanut allergy, portions missing | No nuts for any nut allergy, portion for every food | No nuts and a portion for every food, in two runs |

Each case was run only once or twice, and Gemini's answers vary, so these results do
not prove that every answer will be safe.

## v3: ages 10 to 45

The age limit went up from 19 to 45, so the coach's instructions now say how to train
under 18s, 18 to 34s, and people aged 35 and over. One full-body strength plan
(football midfielder, hard intensity) was checked at each of three ages:

| Age | What the plan did |
|---|---|
| 12 | Body-weight exercises, ball skills, a warning not to lift heavy weights |
| 25 | Light weights, sprint intervals and a harder circuit |
| 43 | Body-weight strength, an extra mobility day, "consult with your doctor before beginning" |

Still to improve: the 43-year-old was told to warm up for 5 to 10 minutes, which is not
longer than the 25-year-old's 10 minutes, even though the prompt asks for longer warm-ups.

## v4: fixes from a full test

| Problem seen in real answers | Change in v4 | Result in v4 |
|---|---|---|
| Hockey was coached as ice hockey (puck, skating) | Renamed the sport "Field hockey" | Two plans, both field hockey |
| Jain meals included potato and carrot | Each diet's rules are now spelled out | No root vegetables in three plans |
| Over-35s had short warm-ups | Warm-up of at least 12 minutes on every training day | 12 minutes on each training day in two plans |
| Head and neck injuries had no rule | Only rest, tactics and slow walking | Seated or standing tactical drills only, in two plans |
| Back injury plans included torso twists | No twisting, deep bending or lifting | No twists in one plan |

## v5: clearer exercises and more variety

Same athlete each time: 26-year-old field hockey midfielder, recovering hip, vegetarian,
milk allergy, "Injury-safe training", temperature 0.2, top-p 0.9.

| Problem seen in v4 | Change in v5 |
|---|---|
| "Standing glute bridges", which is not a standard exercise | Only standard exercises, in their usual position |
| The same workout on two days | No two training days the same |
| "Do not sprint until cleared", though the athlete was already cleared | Explain that harder moves need a separate check |
| First try at v5: walking while watching match footage | Watching is done sitting down |

| Check | v4 (3 runs) | Final v5 (4 runs) |
|---|---|---|
| Plans with an identical repeated training day | 1 of 3 | 0 of 4 |
| Plans with a made-up standing glute exercise | 1 of 3 | 0 of 4 |
| Plans with a walk-and-watch day | 0 of 3 | 0 of 4 (2 of 3 in the first try) |

Still to improve: one v5 plan repeated the same two exercises with slightly higher reps, and
one still said not to return to full-speed drills "until cleared by your doctor".

## v6: realistic drills and a missing injury

Found by testing a 29-year-old cricket batter, "Decision-making drills", hard intensity,
goal "Return after an injury", with no body part tapped.

| Problem seen in v5 | Change | Result |
|---|---|---|
| Sprints and sudden stops for someone returning from an injury, because no injured area was tapped | The app now asks for the injured area before it makes a plan | No plan until it is answered; with "Knee" tapped, one plan had no sprinting or sudden turns |
| "Partner stands behind you" but you must see the ball's colour | Cues must be seen or heard from where the athlete stands | No cues that can't be seen in four plans |
| General speed games, not batting decisions | Each drill must copy a real choice from that position | Front or back foot, leave or drive, run or stay |

Still to improve: one drill called "Spin vs Seam" actually used coloured cards for short and
full balls, so its name did not match what it trained.

## v7: automatic checking and five better features

Before: one real answer for each of 14 different athletes on v6. Five had a clear problem.

| Problem seen in v6 | Change in v7 | Result in v7 |
|---|---|---|
| Rooftop plan for a 12-year-old had high knees and hopping | A place rule that overrides the task | See the table below |
| Match-day routine for someone too injured to play | Plan how to support the team instead | Two of two plans did this |
| Sprinter's warm-up never reached fast running | Last step builds from 60% to 90% speed | Two of two plans did this |
| Meal plans talked about workouts | Food plans stay on food | Two of two plans did this |
| Strength plan for a 24-year-old had no weights | Dumbbells or a loaded backpack, and weekly progress | One of one plan did this |

| Rooftop test, same athlete | v6 | v7 |
|---|---|---|
| Plans with jumping or fast moves | 4 of 4 | 0 of 4 |

### The checker (`checks.py`)

Every plan is now read by simple word checks before it is shown: allergies, diet, risky moves
for leg injuries and rooftops, and seven different days in weekly plans. If something is
wrong, Gemini is told what and asked once more. If it is still wrong, the plan and its PDF
show a red warning. The test log has a "Check" column.

- It caught buttermilk in a drink plan for a milk allergy, and the second answer fixed it.
- It caught two identical days in a meal plan, and the second answer fixed it.
- With a prompt made bad on purpose, 1 of 4 bad plans was fixed and 3 of 4 were left with a
  warning.

Limits: it only knows the words in its lists, so it can miss a food or exercise, and it can
sometimes warn about something harmless.
