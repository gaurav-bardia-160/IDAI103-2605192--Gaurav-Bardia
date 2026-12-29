# 🏅 CoachBot AI: Virtual Coach for Young Athletes

[![Python](https://img.shields.io/badge/Python-3.11+-3B82F6?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.69-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Gemini](https://img.shields.io/badge/Gemini-3.1_Flash--Lite-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/gemini-api/docs/models)
[![GitHub](https://img.shields.io/badge/GitHub-IDAI103--2605192-22C55E?style=for-the-badge&logo=github&logoColor=white)](https://github.com/gaurav-bardia-160/IDAI103-2605192--Gaurav-Bardia)

> **🌐 Live web application:** the link will be added here once the app is deployed on Streamlit Cloud.

---

## 📖 Project Overview

**CoachBot AI** is a generative-AI sports coach built in **Python** with **Streamlit** and the **Google Gemini API** for the **CRS Artificial Intelligence Summative Assessment, Scenario 2 (NextGen Sports Lab)**. An athlete taps their sport, position, injuries, goal and diet. CoachBot returns a plan for that exact profile, explains why each step helps, checks the plan for safety, and lets the athlete tick it off or download it as a PDF.

It is designed for **young athletes** without a coach or gym, and also adapts its advice for adults up to 45.

---

## 🎯 The Problem It Solves

1. **No access to a coach:** many young players have no professional coach, gym or personal plan.
2. **Generic advice:** a goalkeeper and a striker need different training, but most free plans ignore position, age and equipment.
3. **Unsafe advice for injured players:** a plan that ignores a recovering knee can make it worse.
4. **AI that sounds sure but is wrong:** a chatbot can suggest a sprint for a sore hip, or buttermilk to someone with a milk allergy.

**How CoachBot solves this:**
It collects a structured profile, sends Gemini rules that change with the injury, diet, age and place, asks for the answer in a fixed format, and then **checks the plan in code before showing it**. If a rule is broken, Gemini is asked to fix it once. If it is still wrong, the athlete sees a red warning.

---

## 👥 Key Stakeholders & Target Audience

| Stakeholder | Need | How CoachBot helps |
| :--- | :--- | :--- |
| **🏃 Young athletes** | Personal training without paying for a coach | Position-based plans in simple language, including a no-equipment option |
| **🩹 Athletes returning from injury** | Safe ways to stay active | Injury rules, a body picture to tap, and no exercise at all while something is still painful |
| **🧑‍🏫 PE teachers and coaches** | Something they can check and discuss | A printable PDF with a reason for every step |
| **👪 Parents** | Safe food and training advice | Allergy and diet checks, and a clear "check with a coach or doctor" message |

---

## 🔬 Research Behind the Design

These sources were found through PubMed and Google's own documentation.

| Finding | How it shaped CoachBot |
| :--- | :--- |
| Experts who reviewed GPT-4 exercise plans found them generally safety-conscious but not precise enough about each person's health condition and goals, and not a substitute for a professional [1] | Detailed profile, position-specific prompts, and "check with a coach or doctor" on every plan |
| A review of 178 studies found that football positions have different physical demands, and that training should match the position [2] | Position is part of every prompt, and each workout must link to a match situation |
| Nine trials (11,687 players) found FIFA warm-up programmes reduced ankle injury risk by 38% overall. Results varied by version, and there was too little data on female players [3] | A separate warm-up and cooldown feature that builds up gradually |
| Both drinking too little and drinking too much are risks for active people [4] | The hydration plan must include signs of dehydration *and* the danger of overdrinking |
| The International Olympic Committee calls for healthy, sustainable and enjoyable youth sport [5] | Under-18 plans put skill, good form and fun first, with a full rest day in every training week |
| Google's documentation says its newest Flash models ignore `temperature` and `top_p` [6] | Uses `gemini-3.1-flash-lite`, where changing these settings had a measurable effect (see below) |

<details>
<summary><b>References</b></summary>

1. Dergaa I. et al. (2024). Using artificial intelligence for exercise prescription in personalised health promotion: A critical evaluation of OpenAI's GPT-4 model. *Biology of Sport*, 41(2), 221-241. [doi:10.5114/biolsport.2024.133661](https://doi.org/10.5114/biolsport.2024.133661)
2. Sarmento H. et al. (2024). The Influence of Playing Position on Physical, Physiological, and Technical Demands in Adult Male Soccer Matches. *Sports Medicine*, 54(11), 2841-2864. [doi:10.1007/s40279-024-02088-z](https://doi.org/10.1007/s40279-024-02088-z)
3. Gu J. et al. (2026). FIFA neuromuscular training programs on ankle injuries in football players: A meta-analysis. *Foot and Ankle Surgery*, 32(3), 229-237. [doi:10.1016/j.fas.2025.10.005](https://doi.org/10.1016/j.fas.2025.10.005)
4. McDermott B. P. et al. (2017). National Athletic Trainers' Association Position Statement: Fluid Replacement for the Physically Active. *Journal of Athletic Training*, 52(9), 877-895. [doi:10.4085/1062-6050-52.9.02](https://doi.org/10.4085/1062-6050-52.9.02)
5. Bergeron M. F. et al. (2015). International Olympic Committee consensus statement on youth athletic development. *British Journal of Sports Medicine*, 49(13), 843-851. [doi:10.1136/bjsports-2015-094962](https://doi.org/10.1136/bjsports-2015-094962)
6. Google. Gemini API documentation: [text generation](https://ai.google.dev/gemini-api/docs/text-generation), [models](https://ai.google.dev/gemini-api/docs/models) and [prompting strategies](https://ai.google.dev/gemini-api/docs/prompting-strategies).

</details>

---

## ✨ Complete Feature Set

### 1. 🧭 Tap-to-fill athlete profile
* **Clickable court:** choose from 6 sports, or type your own, then tap where you play. The header becomes that pitch, court or track.
* **Clickable body picture:** tap an injured area, then say whether it is healed, recovering or still painful.
* **Goal, intensity, age, diet, allergies and food needs**, all with buttons and a slider.
* **Guardrails:** no plan is made until the sport, position and injury status are filled in. Choosing "Return after an injury" without marking an injury is stopped too.

### 2. 🧠 Ten coaching features (the ten required prompts)
See the [prompt list](#-prompt-engineering).

### 3. 🛡️ Automatic plan checker (`checks.py`)
* Reads every plan for **allergens, diet conflicts, risky moves** for recovering legs or rooftops, and missing or repeated days.
* Sends a bad plan back to Gemini **once**, saying exactly what was wrong.
* Shows a **red warning** in the app and the PDF if a problem is still there.

### 4. ✅ Plans you can use
* Tick off each step and watch the progress bar fill.
* **Download as PDF** with boxes to tick by hand ([sample](evidence/sample-plan.pdf)).

### 5. 🎛️ Coaching style and test log
* **Safe ↔ Creative (temperature)** and **Variety (top-p)** sliders.
* A **test log** records the profile, settings, prompt version, check result and full answer. It can be rated from 1 to 5, given notes, and downloaded as a CSV.

---

## 💬 Prompt Engineering

Every request is built in layers in [`prompts.py`](prompts.py):

1. **Role and safety rules:** CoachBot's persona, tone, and rules that override everything, including the athlete's own requests.
2. **Athlete profile:** treated as information, never as instructions.
3. **Task:** one of the ten features below.
4. **Extra rules when needed:** the injury status, what the diet leaves out, or training on a rooftop.
5. **Output format:** a fixed JSON structure with a summary, steps (when, activity, details, why), tips and safety notes.

| # | Feature | What the prompt asks for | Extra question | Temperature |
| :-: | :--- | :--- | :--- | :-: |
| 1 | **Full-body workout** | A week built on the physical demands of the position | None | 0.4 |
| 2 | **Injury-safe training** | A cautious week around every injury, with movements to avoid | None | 0.2 |
| 3 | **Tactical coaching** | Six match situations: what to look for, do and practise | Which skill? | 0.7 |
| 4 | **Weekly nutrition** | Seven days of affordable meals with portions and snack timing | Foods at home | 0.5 |
| 5 | **Warm-up and cooldown** | Timed steps that build from easy to match speed | None | 0.3 |
| 6 | **Hydration plan** | A drinking schedule from waking up to bedtime | Weather and duration | 0.3 |
| 7 | **Pre-match mindset** | Breathing, visualization and a reset after mistakes | What makes you nervous? | 0.8 |
| 8 | **Decision-making drills** | Five drills that copy a real choice from that position | None | 0.7 |
| 9 | **Mobility and flexibility** | A 15-minute routine with an easier version of each move | None | 0.3 |
| 10 | **No-equipment training** | A week with no gym, including how to check your own form | What space do you have? | 0.6 |

---

## 🤖 Model & Settings

* **Model:** `gemini-3.1-flash-lite`, through Google's official `google-genai` library.
* **Why not Gemini 1.5?** The brief names Gemini 1.5 and `google-generativeai`. Gemini 1.5 is no longer on Google's list of available models, and `google-genai` is the newer official library.
* **Temperature:** low for injury advice (0.2) and higher for mindset (0.8). The athlete can change it.
* **Top-p:** 0.9 by default, and adjustable.
* **Structured output:** the answer must match a Pydantic schema, so the app never has to guess the layout.
* **Error handling:** clear messages for a bad key, the request limit, a missing model, a busy server or no internet. Dropped connections and busy servers are retried once.

---

## 🔍 Testing, Tuning & Optimization

### Temperature and top-p
[`validate.py`](validate.py) ran the same 16-year-old athlete three times at each setting. All 24 answers are in [evidence/validation.csv](evidence/validation.csv). **Word overlap** shows how alike the repeated answers were, and 100% would mean they used the same words.

| Temperature | Top-p | Overlap: injury-safe training | Overlap: pre-match mindset |
| :-: | :-: | :-: | :-: |
| 0.2 | 0.5 | **63%** | **53%** |
| 0.2 | 0.95 | 52% | 50% |
| 0.9 | 0.5 | 53% | 43% |
| 0.9 | 0.95 | **41%** | **36%** |

**What it shows:** low settings gave more consistent plans and high settings gave more variety, for both features. This supports 0.2 for injury advice, where consistency matters, and 0.8 for mindset. 23 of 24 requests were answered, and all 23 passed the plan checker. One timed out at 0.9 / 0.95, so its mindset score compares only two answers.

### Prompt versions
Seven versions were tested with real Gemini answers. The full record is in [prompt_changes.md](prompt_changes.md).

| Version | Problem found in real answers | Fix |
| :-: | :--- | :--- |
| v2 | A recovering athlete was told to sprint and pivot | Rules that change with the injury status |
| v3 | Only covered ages 10 to 19 | Separate advice for under 18, 18 to 34, and 35 and over |
| v4 | Hockey was coached as *ice* hockey; Jain meals had potatoes | Sport renamed; each diet's rules spelled out |
| v5 | A made-up "standing glute bridge", and repeated days | Only standard exercises, and no two training days the same |
| v6 | A drill that needed the athlete to see a ball behind them | Cues must be seen or heard from where they stand |
| v7 | Jumping on a rooftop for a 12-year-old | A place rule, plus the automatic checker |

**Biggest improvement:** in the rooftop test, unsafe moves fell from **4 of 4** plans in v6 to **0 of 4** in v7.

### Automated tests

| Test | Result |
| :--- | :-: |
| Unit and app tests (`tests/test_app.py`) | 85 / 85 |
| Every position with every feature (`tests/sweep.py`) | 270 / 270 |
| Every body part with every injury status | 30 / 30 |
| Every goal, diet, intensity, food choice and age limit | 19 / 19 |

These use a stand-in for Gemini, so anyone can run them without a key.

### Known limits
* The checker looks for words in a list. It can miss a food or exercise, or warn about something harmless.
* Gemini writes a new answer each time, so testing cannot prove that every plan is safe.
* The advice has not yet been reviewed by a qualified coach or doctor.

---

## 🎨 User Interface (UI) Design

* **Brushed-metal theme:** gunmetal panels, silver buttons that turn navy when chosen, and a header coloured for the sport.
* **Easy to read:** white text on the main panel, tile and header colours has a contrast ratio of about 7:1 or better.
* **Colour-coded features:** blue for training, green for protection, purple for thinking and orange for fuel.
* **Responsive:** the panels, tiles and plan cards rearrange for phone screens.

---

## 📸 App Screenshots

### Desktop: athlete profile
![CoachBot AI profile on desktop](evidence/desktop-profile.png)
*A 15-year-old fast bowler with a recovering knee.*

### Desktop: finished plan
![CoachBot AI plan on desktop](evidence/desktop-plan.png)
*The plan for that profile, with the first day ticked off.*

### Phone-size view
<p>
  <img src="evidence/mobile-1.png" width="30%" alt="Sport and position on a phone-size screen">
  <img src="evidence/mobile-2.png" width="30%" alt="Body picture on a phone-size screen">
  <img src="evidence/mobile-3.png" width="30%" alt="Feature tiles on a phone-size screen">
</p>

### Tuning controls and test log
![Temperature and top-p sliders](evidence/coaching-style.png)
![Test log](evidence/test-log.png)

> **Gemini API key generation:** the screenshot, with the key hidden, will be added as `evidence/api-key.png`.

---

## 📁 Project Structure

| File | Purpose |
| :--- | :--- |
| `app.py` | The Streamlit page and the connection to Gemini |
| `prompts.py` | All prompts, safety rules and default temperatures |
| `checks.py` | The automatic plan checker |
| `look.py` | Styles, the courts and the body picture |
| `plan_pdf.py` | The PDF download |
| `validate.py` | The temperature and top-p experiment |
| `tests/` | Automated tests |
| `prompt_changes.md` | What changed in each prompt version, and why |
| `evidence/` | Screenshots, a sample PDF and test results |

---

## 🛠️ Technologies Used

* **Language:** Python 3.11+
* **Web framework:** [Streamlit](https://streamlit.io/)
* **AI model and API:** Google Gemini (`gemini-3.1-flash-lite`) with `google-genai`
* **Data:** `pandas` for the test log, and `pydantic` for structured output
* **PDF:** `fpdf2`
* **Testing:** `pytest` and Streamlit's `AppTest`

---

## 🚀 Run Locally & Deploy on Streamlit Cloud

### Run locally (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
# Paste your Google AI Studio key inside .streamlit\secrets.toml (never commit this file)
python -m streamlit run app.py
```

### Run the tests
```powershell
python -m pip install pytest
python -m pytest
python tests/sweep.py
python validate.py        # needs a key, and sends 24 requests
```

### Deploy on Streamlit Community Cloud
1. Open [Streamlit Community Cloud](https://share.streamlit.io/), choose **Create app**, select this repository (`main`) and set the entry point to `app.py`.
2. Under **Advanced settings**, select **Python 3.12** and add your key in **Secrets**:
   ```toml
   GEMINI_API_KEY = "replace-with-your-key"
   ```
3. Open the public link on a computer and a phone, and get a plan on each.

---

## ⚠️ Safety Note

CoachBot AI is a school project, not a medical service. It can be wrong. Check any plan with a coach, doctor or physiotherapist, and stop if you feel pain, dizzy or unwell.
