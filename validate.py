"""Compare temperature and top-p settings with real Gemini answers.

Each setting is run several times for the same athlete, without the automatic
correction step, so the numbers show what Gemini does on its first try.

    python validate.py              every setting, 3 runs each (24 requests)
    python validate.py --runs 1     a quicker check

Full answers are saved in evidence/validation.csv.
"""

import argparse
import re
import time
from itertools import combinations
from pathlib import Path

import pandas as pd

from app import ask_gemini, plan_as_text
from checks import find_problems
from prompts import PROMPT_VERSION, build_prompt

ATHLETE = {
    "Sport": "Field hockey", "Position": "Midfielder", "Age": 16,
    "Main goal": "Return after an injury", "Training intensity": "Moderate",
    "Injuries or risk areas": "Hip",
    "Injury status": "Recovering, and cleared to train by a doctor",
    "Diet": "Vegetarian", "Food allergies": "Milk",
    "Calorie goal": "Enough for my normal training",
}
CASES = {"Injury-safe training": "", "Pre-match mindset": "missing an easy pass"}
SETTINGS = [(0.2, 0.5), (0.2, 0.95), (0.9, 0.5), (0.9, 0.95)]


def overlap(texts):
    """How similar repeated answers are: 100 means they use exactly the same words."""
    words = [set(re.findall(r"[a-z]+", text.lower())) for text in texts]
    scores = [len(a & b) / len(a | b) for a, b in combinations(words, 2)]
    return round(100 * sum(scores) / len(scores)) if scores else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=3)
    runs = parser.parse_args().runs

    rows, summary = [], []
    for feature, extra in CASES.items():
        for temperature, top_p in SETTINGS:
            group = []
            for run in range(1, runs + 1):
                start = time.time()
                try:
                    plan = ask_gemini(build_prompt(feature, ATHLETE, extra), temperature, top_p)
                except Exception as error:  # keep going, and record what failed
                    rows.append({"Feature": feature, "Temperature": temperature, "Top-p": top_p,
                                 "Run": run, "Check": f"ERROR {type(error).__name__}"})
                    continue
                problems = find_problems(feature, ATHLETE, extra, plan)
                row = {
                    "Feature": feature, "Temperature": temperature, "Top-p": top_p, "Run": run,
                    "Prompt version": PROMPT_VERSION, "Seconds": round(time.time() - start, 1),
                    "Check": "; ".join(problems) or "Passed",
                    "Answer": plan_as_text({"title": feature, "plan": plan}),
                }
                rows.append(row)
                group.append(row | {"Activities": {step.activity.lower() for step in plan.plan}})
                time.sleep(4)  # stay under the free request limit
            summary.append({
                "Feature": feature, "Temperature": temperature, "Top-p": top_p,
                "Answers": f"{len(group)}/{runs}",
                "Passed check": sum(row["Check"] == "Passed" for row in group),
                "Word overlap %": overlap([row["Answer"] for row in group]),
                "Different activities": len(set().union(*(row["Activities"] for row in group))),
                "Median seconds": pd.Series([row["Seconds"] for row in group]).median(),
            })
            print(summary[-1], flush=True)

    folder = Path("evidence")
    folder.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(folder / "validation.csv", index=False, encoding="utf-8-sig")
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()
